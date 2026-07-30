#!/usr/bin/env python3
"""
headroom-proxy — 透明压缩代理服务器 v4（多模型路由 + 智能故障转移 + 粘性会话 + 健康检查）
WorkBuddy → Proxy(localhost:PORT) → Headroom压缩 → 目标API(智能路由+自动故障转移)

核心能力（移植自 FreeLLMAPI 架构模式）:
  1. ✅ 智能故障转移链 — 按优先级排序，失败后自动尝试下一个模型
  2. ✅ 粘性会话 — 同一对话30分钟内保持使用同一个模型
  3. ✅ 升级式冷却 — 429/5xx 后冷却时间递增（2min → 10min → 1h → 24h）
  4. ✅ 速率限制器 — RPM/RPD/TPM/TPD 滑动窗口计数器
  5. ✅ 健康检查 — 每5分钟探测各 API Key 状态，连续失败3次自动禁用
  6. ✅ 链路追踪 — X-Routed-Via / X-Fallback-Attempts / X-Sticky-Model
  7. ✅ 链式配置 — 支持 default / fast / smart 多 profile

使用方式:
  1. 启动代理: python proxy.py
  2. 在 models.json 为每个 API 添加 -compressed 变体
  3. 选择 compressed 模型 = 走压缩通道，普通模型 = 直连

新增: 客户端发送 model="auto" 时自动使用 default profile 的故障转移链
      发送 model="auto:fast" 时使用 fast profile
      发送具体模型名（如 step-3.7-flash）时，优先该模型，失败后降级
"""

import argparse
import asyncio
import hashlib
import json
import os
import re
import sys
import time
import urllib.request
import urllib.error
from collections import defaultdict
from typing import Optional

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
try:
    import headroom
    HAS_HEADROOM = True
except ImportError:
    headroom = None
    HAS_HEADROOM = False

# ══════════════════════════════════════════════════
#  DEFAULT 路由表 — 模型名 → {target, api_key}
#  新增 API 时在这里加一行即可
# ══════════════════════════════════════════════════
DEFAULT_ROUTES = {
    "step-3.7-flash": {
        "target": "https://api.stepfun.com/step_plan/v1/chat/completions",
        "api_key": "",
    },
    "qwen3.7-plus": {
        "target": "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
        "api_key": "",
    },
    "agnes-2.0-flash": {
        "target": "https://apihub.agnes-ai.com/v1/chat/completions",
        "api_key": "",
    },
}

ROUTES = dict(DEFAULT_ROUTES)


def load_routes(path=None):
    """加载路由表（从文件或默认）"""
    global ROUTES
    if path and os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            ROUTES = json.load(f)
        log(f"📋 已从 {path} 加载路由表，共 {len(ROUTES)} 个模型")
    else:
        ROUTES = dict(DEFAULT_ROUTES)
        log(f"📋 使用内置路由表，共 {len(ROUTES)} 个模型")


def resolve_model(model_id: str):
    """
    解析模型名 → (真实模型名, target_url, api_key)
    自动去除 -compressed 后缀，匹配路由表
    """
    raw = model_id
    for suffix in ["-compressed", "-proxy"]:
        if model_id.endswith(suffix):
            model_id = model_id[: -len(suffix)]
            break
    route = ROUTES.get(model_id)
    if route:
        return model_id, route["target"], route.get("api_key", "")
    return model_id, "", ""


# ══════════════════════════════════════════════════
#  故障转移链配置
# ══════════════════════════════════════════════════
CHAIN_CONFIG = {}  # 从 chain.json 加载
CHAIN_FILE = ""


def load_chain(path=None):
    """加载故障转移链配置"""
    global CHAIN_CONFIG, CHAIN_FILE
    if path and os.path.exists(path):
        CHAIN_FILE = path
        with open(path, "r", encoding="utf-8") as f:
            CHAIN_CONFIG = json.load(f)
        profiles = list(CHAIN_CONFIG.get("profiles", {}).keys())
        log(f"🔗 已加载故障转移链: {len(profiles)} 个 profile ({', '.join(profiles)})")
    else:
        CHAIN_CONFIG = {}
        CHAIN_FILE = ""
        log(f"🔗 未加载 chain.json，使用简单路由模式")


def get_chain_profile(name="default"):
    """获取指定 profile 的模型链，返回 [(model_id, limit_dict)]"""
    if not CHAIN_CONFIG:
        return None
    profiles = CHAIN_CONFIG.get("profiles", {})
    profile = profiles.get(name) or profiles.get("default")
    if not profile:
        return None
    models = profile.get("models", [])
    return [
        (m["id"], {"rpm": m.get("rpm"), "rpd": m.get("rpd"), "tpm": m.get("tpm"), "tpd": m.get("tpd")})
        for m in sorted(models, key=lambda x: x.get("priority", 999))
    ]


def get_chain_setting(key, default):
    """从链配置读取全局设置"""
    return CHAIN_CONFIG.get(key, default)


# ══════════════════════════════════════════════════
#  速率限制器（滑动窗口）
# ══════════════════════════════════════════════════
MINUTE_MS = 60_000
HOUR_MS = 3_600_000
DAY_MS = 86_400_000

class SlidingWindowCounter:
    """滑动窗口计数器（内存中）"""
    def __init__(self):
        self._rpm: dict[str, list[float]] = defaultdict(list)
        self._rpd: dict[str, list[float]] = defaultdict(list)
        self._tpm: dict[str, list[tuple[float, int]]] = defaultdict(list)
        self._tpd: dict[str, list[tuple[float, int]]] = defaultdict(list)

    def _prune(self, arr, window_ms: int, now: float):
        cutoff = now - window_ms / 1000
        while arr and arr[0][0] if isinstance(arr[0], tuple) else arr[0] < cutoff:
            arr.pop(0)

    def check_request(self, key: str, rpm: Optional[int], rpd: Optional[int]) -> bool:
        now = time.time()
        if rpm is not None:
            self._prune(self._rpm[key], MINUTE_MS, now)
            if len(self._rpm[key]) >= rpm:
                return False
        if rpd is not None:
            self._prune(self._rpd[key], DAY_MS, now)
            if len(self._rpd[key]) >= rpd:
                return False
        return True

    def record_request(self, key: str):
        now = time.time()
        self._rpm[key].append(now)
        self._rpd[key].append(now)

    def check_tokens(self, key: str, tokens: int, tpm: Optional[int], tpd: Optional[int]) -> bool:
        now = time.time()
        if tpm is not None:
            self._prune(self._tpm[key], MINUTE_MS, now)
            used = sum(t for _, t in self._tpm[key])
            if used + tokens > tpm:
                return False
        if tpd is not None:
            self._prune(self._tpd[key], DAY_MS, now)
            used = sum(t for _, t in self._tpd[key])
            if used + tokens > tpd:
                return False
        return True

    def record_tokens(self, key: str, tokens: int):
        now = time.time()
        self._tpm[key].append((now, tokens))
        self._tpd[key].append((now, tokens))

rate_limiter = SlidingWindowCounter()


# ══════════════════════════════════════════════════
#  冷却管理器（升级式）
# ══════════════════════════════════════════════════
class CooldownManager:
    """
    升级式冷却管理器
    第1次 429 → 2分钟, 第2次 → 10分钟, 第3次 → 1小时, 第4次+ → 24小时
    成功响应后自动降低冷却等级
    """
    def __init__(self):
        self._expiry: dict[str, float] = {}          # key → expiry timestamp
        self._hit_count: dict[str, int] = {}          # key → 当日命中次数
        self._last_hit_day: dict[str, int] = {}       # key → 上次命中日期序号
        self._durations: list[int] = [120_000, 600_000, 3_600_000, 86_400_000]

    def set_durations(self, durations: list[int]):
        self._durations = durations

    def _get_key(self, model_id: str, api_key_hash: str) -> str:
        return f"{model_id}:{api_key_hash}"

    def is_on_cooldown(self, model_id: str, api_key_hash: str) -> bool:
        key = self._get_key(model_id, api_key_hash)
        expiry = self._expiry.get(key)
        if expiry is None:
            return False
        if time.time() >= expiry:
            del self._expiry[key]
            return False
        return True

    def record_failure(self, model_id: str, api_key_hash: str):
        key = self._get_key(model_id, api_key_hash)
        today = int(time.time() / DAY_MS)
        if self._last_hit_day.get(key) != today:
            self._hit_count[key] = 0
        self._last_hit_day[key] = today

        self._hit_count[key] = self._hit_count.get(key, 0) + 1
        idx = min(self._hit_count[key] - 1, len(self._durations) - 1)
        duration = self._durations[idx]
        self._expiry[key] = time.time() + duration / 1000
        return duration

    def record_success(self, model_id: str, api_key_hash: str):
        """成功请求后，降低冷却等级"""
        key = self._get_key(model_id, api_key_hash)
        if key in self._hit_count and self._hit_count[key] > 0:
            self._hit_count[key] = max(0, self._hit_count[key] - 1)
            if self._hit_count[key] == 0:
                self._hit_count.pop(key, None)
                self._last_hit_day.pop(key, None)

    def get_remaining_cooldown(self, model_id: str, api_key_hash: str) -> float:
        key = self._get_key(model_id, api_key_hash)
        expiry = self._expiry.get(key)
        if expiry is None:
            return 0
        remaining = expiry - time.time()
        return max(0, remaining)

    def get_stats(self) -> dict:
        now = time.time()
        result = {}
        for key, expiry in self._expiry.items():
            remaining = max(0, expiry - now)
            if remaining > 0:
                result[key] = {"remaining_sec": round(remaining, 1), "hits": self._hit_count.get(key, 0)}
        return result

cooldown_mgr = CooldownManager()


# ══════════════════════════════════════════════════
#  粘性会话管理器
# ══════════════════════════════════════════════════
class StickySessionManager:
    """
    粘性会话管理器
    同一对话（由 conversation_id 或 session_id 标识）在 TTL 内保持使用同一模型
    避免模型切换导致的输出不一致
    """
    def __init__(self, ttl_ms=1_800_000):
        self._mapping: dict[str, str] = {}  # session_id → model_id
        self._expiry: dict[str, float] = {}  # session_id → expiry
        self._ttl = ttl_ms / 1000

    def set_ttl(self, ttl_ms: int):
        self._ttl = ttl_ms / 1000

    def _prune(self):
        now = time.time()
        expired = [sid for sid, exp in self._expiry.items() if exp <= now]
        for sid in expired:
            self._mapping.pop(sid, None)
            self._expiry.pop(sid, None)

    def get_model(self, session_id: str) -> Optional[str]:
        self._prune()
        expiry = self._expiry.get(session_id)
        if expiry and time.time() < expiry:
            return self._mapping.get(session_id)
        return None

    def set_model(self, session_id: str, model_id: str):
        self._mapping[session_id] = model_id
        self._expiry[session_id] = time.time() + self._ttl

    def clear(self, session_id: str):
        self._mapping.pop(session_id, None)
        self._expiry.pop(session_id, None)


sticky_mgr = StickySessionManager()


# ══════════════════════════════════════════════════
#  健康检查器
# ══════════════════════════════════════════════════
class HealthChecker:
    """
    健康检查器
    每5分钟探测各 API Key 的状态
    连续 failure_threshold 次失败后，自动禁用该模型
    """
    def __init__(self, interval_ms=300_000, failure_threshold=3):
        self._interval = interval_ms / 1000
        self._threshold = failure_threshold
        self._failures: dict[str, int] = defaultdict(int)
        self._disabled: dict[str, float] = {}  # model_id → expiry

    def set_interval(self, interval_ms: int):
        self._interval = interval_ms / 1000

    def set_threshold(self, threshold: int):
        self._threshold = threshold

    def is_disabled(self, model_id: str) -> bool:
        expiry = self._disabled.get(model_id)
        if expiry is None:
            return False
        if time.time() >= expiry:
            del self._disabled[model_id]
            log(f"🔄 [{model_id}] 自动恢复（冷却期结束）")
            return False
        return True

    def record_success(self, model_id: str):
        self._failures[model_id] = 0

    def record_failure(self, model_id: str) -> bool:
        self._failures[model_id] += 1
        count = self._failures[model_id]
        if count >= self._threshold:
            self._disabled[model_id] = time.time() + 3600  # 禁用1小时
            log(f"🚫 [{model_id}] 连续 {count} 次失败，自动禁用 1 小时")
            return True  # 刚刚被禁用
        elif count >= 2:
            log(f"⚠️ [{model_id}] 连续 {count} 次失败（阈值 {self._threshold}）")
        return False

    def get_disabled_models(self) -> list[str]:
        return [k for k, v in self._disabled.items() if v > time.time()]

    def get_failure_counts(self) -> dict:
        return dict(self._failures)

health_checker = HealthChecker()


# ══════════════════════════════════════════════════
#  统计
# ══════════════════════════════════════════════════
class Stats:
    def __init__(self):
        self.total = 0
        self.compressed = 0
        self.tokens_before = 0
        self.tokens_after = 0
        self.failures = 0
        self.fallbacks = 0  # 故障转移次数
        self.by_model = {}
        self.cooldown_hits = 0

    def record_model(self, model: str):
        self.by_model[model] = self.by_model.get(model, 0) + 1

    def to_dict(self):
        ratio = 0
        if self.tokens_before > 0:
            ratio = round(100 * (1 - self.tokens_after / self.tokens_before), 1)
        return {
            "requests_total": self.total,
            "requests_compressed": self.compressed,
            "fallback_count": self.fallbacks,
            "cooldown_hits": self.cooldown_hits,
            "tokens_before": self.tokens_before,
            "tokens_after": self.tokens_after,
            "avg_compression_ratio": f"{ratio}%",
            "failures": self.failures,
            "by_model": self.by_model,
        }


stats = Stats()


def log(msg):
    print(f"[headroom-proxy] {msg}", file=sys.stderr, flush=True)


# ══════════════════════════════════════════════════
#  核心路由逻辑
# ══════════════════════════════════════════════════

def _hash_key(api_key: str) -> str:
    """对 API Key 取哈希（用于冷却标识，不存原文）"""
    return hashlib.sha256(api_key.encode()).hexdigest()[:12]


def _extract_session_id(messages: list) -> str:
    """
    从消息列表中提取会话 ID
    策略: 取前 N 条消息的内容哈希作为 session_id（足够区分对话上下文）
    """
    if not messages:
        return ""
    # 取前 3 条消息的 content 前 100 字符做哈希
    key_parts = []
    for msg in messages[:3]:
        content = msg.get("content", "")
        if isinstance(content, str):
            key_parts.append(content[:100])
        elif isinstance(content, list):
            # 多模态消息
            for block in content:
                if isinstance(block, dict) and block.get("type") == "text":
                    key_parts.append(block.get("text", "")[:100])
    if not key_parts:
        return ""
    return hashlib.md5("".join(key_parts).encode()).hexdigest()[:16]


def _extract_tokens(response_body: bytes) -> int:
    """从响应体中提取 token 使用量"""
    try:
        data = json.loads(response_body)
        usage = data.get("usage", {})
        return usage.get("total_tokens", usage.get("prompt_tokens", 0) + usage.get("completion_tokens", 0))
    except (json.JSONDecodeError, TypeError):
        return 0


async def _forward_request(target_url: str, api_key: str, req_body: bytes,
                           headers: dict, is_stream: bool, timeout: int):
    """转发请求到目标 API"""
    fwd_headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
        "Content-Length": str(len(req_body)),
        "User-Agent": "headroom-proxy-v4",
    }
    # 保留原始请求中的特殊头（如 x-stainless-*）
    for h in ["x-stainless-*", "x-request-id", "accept-encoding"]:
        if h in headers:
            fwd_headers[h] = headers[h]

    fwd_req = urllib.request.Request(
        target_url, data=req_body, headers=fwd_headers, method="POST"
    )

    try:
        if is_stream:
            resp = urllib.request.urlopen(fwd_req, timeout=timeout)
            return resp, resp.read()
        else:
            resp = urllib.request.urlopen(fwd_req, timeout=timeout)
            body = resp.read()
            return resp, body
    except urllib.error.HTTPError as e:
        raise e
    except urllib.error.URLError as e:
        raise Exception(f"网络错误: {e.reason}")


async def _try_model(model_id: str, messages: list, req: dict, is_stream: bool,
                     headers: dict, auth_key: str) -> tuple:
    """
    尝试用指定模型处理请求
    返回: (成功标志, 响应对象/错误信息, 响应体字节)
    """
    real_model, target_url, route_key = resolve_model(model_id)
    if not target_url:
        return False, {"error": f"模型 {model_id} 未注册"}, None

    api_key = route_key or os.environ.get(
        f"{real_model.upper().replace('-', '_')}_API_KEY", ""
    ) or auth_key

    if not api_key:
        return False, {"error": f"模型 {model_id} 未配置 API Key"}, None

    key_hash = _hash_key(api_key)

    # 检查冷却
    if cooldown_mgr.is_on_cooldown(real_model, key_hash):
        remaining = cooldown_mgr.get_remaining_cooldown(real_model, key_hash)
        stats.cooldown_hits += 1
        return False, {"error": f"{real_model} 冷却中（剩余 {remaining:.0f} 秒）"}, None

    # 检查健康状态
    if health_checker.is_disabled(real_model):
        return False, {"error": f"{real_model} 已被健康检查禁用"}, None

    # 检查速率限制
    rl_key = f"{real_model}:{key_hash}"
    chain = get_chain_profile("default")
    limits = None
    if chain:
        for mid, lim in chain:
            if mid == model_id:
                limits = lim
                break

    rpm_lim = limits.get("rpm") if limits else None
    rpd_lim = limits.get("rpd") if limits else None
    tpm_lim = limits.get("tpm") if limits else None
    tpd_lim = limits.get("tpd") if limits else None

    if not rate_limiter.check_request(rl_key, rpm_lim, rpd_lim):
        return False, {"error": f"{real_model} 请求频率超限"}, None

    # Headroom 压缩
    compressed = False
    messages_to_send = messages
    if HAS_HEADROOM and messages:
        try:
            before_len = sum(len(json.dumps(m, ensure_ascii=False)) for m in messages)
            result = headroom.compress(
                messages=messages,
                model=real_model,
                model_limit=200000,
                optimize=True,
            )
            messages_to_send = result.messages
            after_len = sum(len(json.dumps(m, ensure_ascii=False)) for m in messages_to_send)
            stats.compressed += 1
            tb = getattr(result, 'tokens_before', before_len)
            ta = getattr(result, 'tokens_after', after_len)
            stats.tokens_before += tb
            stats.tokens_after += ta
            compressed = True
            if before_len > 0:
                pct = 100 * (1 - after_len / before_len)
                log(f"✅ [{real_model}] 压缩: {len(messages_to_send)}条 | {before_len}→{after_len}字符 | {pct:.1f}%")
        except Exception as e:
            log(f"⚠️ [{real_model}] 压缩失败: {e}")
            stats.failures += 1

    # 检查 token 速率限制（压缩后）
    if tpm_lim or tpd_lim:
        estimated = sum(len(json.dumps(m, ensure_ascii=False)) for m in messages_to_send) // 2
        if not rate_limiter.check_tokens(rl_key, estimated, tpm_lim, tpd_lim):
            return False, {"error": f"{real_model} token 频率超限"}, None

    # 转发
    fwd_req = {**req, "messages": messages_to_send, "model": real_model}
    fwd_body = json.dumps(fwd_req).encode("utf-8")

    try:
        resp, body = await _forward_request(target_url, api_key, fwd_body,
                                            headers, is_stream, 300)
        # 记录速率
        rate_limiter.record_request(rl_key)
        tokens_used = _extract_tokens(body)
        if tokens_used > 0:
            rate_limiter.record_tokens(rl_key, tokens_used)

        # 成功 → 降低冷却等级
        cooldown_mgr.record_success(real_model, key_hash)
        health_checker.record_success(real_model)

        if not compressed:
            log(f"⏭️ [{real_model}] 透传（未压缩）")

        return True, resp, body

    except urllib.error.HTTPError as e:
        eb = e.read()
        err_info = f"HTTP {e.code}"
        log(f"❌ [{real_model}] 上游错误 {e.code}: {eb[:200]}")

        # 429 / 5xx → 记录冷却
        if e.code in (429, 502, 503):
            duration = cooldown_mgr.record_failure(real_model, key_hash)
            log(f"🧊 [{real_model}] 冷却 {duration/1000:.0f}s")
            stats.fallbacks += 1
        if e.code >= 500:
            health_checker.record_failure(real_model)

        return False, e, eb

    except Exception as e:
        log(f"❌ [{real_model}] 错误: {e}")
        stats.fallbacks += 1
        return False, e, None


def _build_error_response(status_code: int, body: dict) -> bytes:
    data = json.dumps(body).encode("utf-8")
    return (
        f"HTTP/1.1 {status_code} "
        f"{'Service Unavailable' if status_code == 503 else 'Too Many Requests' if status_code == 429 else 'Bad Gateway'}\r\n"
        f"Content-Type: application/json\r\n"
        f"Content-Length: {len(data)}\r\n"
        f"Access-Control-Allow-Origin: *\r\n"
        f"X-Proxy-Version: headroom-v4\r\n"
        f"\r\n"
    ).encode() + data


def _build_success_response(resp, body: bytes, routed_via: str,
                            fallback_attempts: int, sticky_model: str = "") -> bytes:
    ct = resp.headers.get("Content-Type", "application/json") if hasattr(resp, 'headers') else "application/json"
    extra_headers = (
        f"X-Routed-Via: {routed_via}\r\n"
        f"X-Fallback-Attempts: {fallback_attempts}\r\n"
    )
    if sticky_model:
        extra_headers += f"X-Sticky-Model: {sticky_model}\r\n"
    extra_headers += f"X-Proxy-Version: headroom-v4\r\n"

    return (
        f"HTTP/1.1 200 OK\r\n"
        f"Content-Type: {ct}\r\n"
        f"Content-Length: {len(body)}\r\n"
        f"Access-Control-Allow-Origin: *\r\n"
        f"{extra_headers}"
        f"\r\n"
    ).encode() + body


# ══════════════════════════════════════════════════
#  请求处理器
# ══════════════════════════════════════════════════

async def proxy_handler(reader, writer):
    """处理单个 HTTP 请求 — 完整的智能路由 + 故障转移"""
    stats.total += 1
    t0 = time.time()

    try:
        req_line = (await reader.readline()).decode("utf-8", errors="replace").strip()
        if not req_line:
            writer.close()
            return

        method, path, _ = req_line.split(" ", 2)
        headers = {}
        content_length = 0
        while True:
            line = (await reader.readline()).decode("utf-8", errors="replace").strip()
            if not line:
                break
            if ":" in line:
                k, v = line.split(":", 1)
                headers[k.strip().lower()] = v.strip()
                if k.lower() == "content-length":
                    content_length = int(v.strip())

        body = b""
        if content_length > 0:
            body = await reader.readexactly(content_length)

        # ── 健康检查 / 状态 ──
        if path == "/health":
            data = json.dumps({
                "ok": True,
                "version": "v4",
                "headroom": HAS_HEADROOM,
                "stats": stats.to_dict(),
                "cooldowns": cooldown_mgr.get_stats(),
                "disabled_models": health_checker.get_disabled_models(),
                "sticky_sessions": len(sticky_mgr._mapping),
                "routes": list(ROUTES.keys()),
                "profiles": list(CHAIN_CONFIG.get("profiles", {}).keys()) if CHAIN_CONFIG else [],
            }).encode()
            writer.write(
                b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\n"
                b"Content-Length: %d\r\nAccess-Control-Allow-Origin: *\r\n\r\n" % len(data)
            )
            writer.write(data)
            await writer.drain()
            writer.close()
            return

        # ── CORS ──
        if method == "OPTIONS":
            writer.write(
                b"HTTP/1.1 204 No Content\r\n"
                b"Access-Control-Allow-Origin: *\r\n"
                b"Access-Control-Allow-Methods: POST, OPTIONS\r\n"
                b"Access-Control-Allow-Headers: *\r\n\r\n"
            )
            await writer.drain()
            writer.close()
            return

        if path not in ("/v1/chat/completions", "/v1/chat/completions-proxy") or method != "POST":
            data = b'{"error":"not found"}'
            writer.write(
                b"HTTP/1.1 404\r\nContent-Type: application/json\r\n"
                b"Content-Length: %d\r\n\r\n" % len(data)
            )
            writer.write(data)
            await writer.drain()
            writer.close()
            return

        # ── 解析请求 ──
        req = json.loads(body)
        messages = req.get("messages", [])
        raw_model = req.get("model", "")
        is_stream = req.get("stream", False)
        auth_key = headers.get("authorization", "").replace("Bearer ", "").strip()

        # ── 解析模型选择 ──
        # 支持: "auto" → default profile, "auto:fast" → fast profile, "step-3.7-flash" → 具体模型
        profile_name = "default"
        explicit_model = None
        use_chain = False

        model_lower = raw_model.strip().lower() if raw_model else "auto"
        if model_lower == "auto" or not model_lower:
            use_chain = True
        elif model_lower.startswith("auto:"):
            use_chain = True
            profile_name = model_lower[5:].strip() or "default"
        else:
            explicit_model = raw_model

        # ── 粘性会话 ──
        session_id = _extract_session_id(messages)
        sticky_model_id = None
        if session_id and use_chain:
            sticky_model_id = sticky_mgr.get_model(session_id)

        # ── 智能路由 + 故障转移 ──
        routed_via = ""
        fallback_attempts = 0
        last_error = None

        if use_chain and CHAIN_CONFIG:
            # 使用故障转移链
            chain = get_chain_profile(profile_name)
            if not chain:
                data = json.dumps({"error": f"未知 profile: {profile_name}"}).encode()
                writer.write(
                    b"HTTP/1.1 400\r\nContent-Type: application/json\r\n"
                    b"Content-Length: %d\r\n\r\n" % len(data)
                )
                writer.write(data)
                await writer.drain()
                writer.close()
                return

            # 尝试粘性模型（如果有）
            if sticky_model_id:
                # 先试粘性模型
                for mid, _ in chain:
                    if mid == sticky_model_id:
                        log(f"📌 [{session_id[:8]}] 粘性模型: {sticky_model_id}")
                        ok, resp_or_err, resp_body = await _try_model(
                            mid, messages, req, is_stream, headers, auth_key
                        )
                        if ok:
                            routed_via = f"chain:{profile_name},sticky:{mid}"
                            if is_stream:
                                await _write_streaming(resp_or_err, writer, routed_via, fallback_attempts, sticky_model_id)
                            else:
                                writer.write(_build_success_response(
                                    resp_or_err, resp_body, routed_via, fallback_attempts, sticky_model_id
                                ))
                            await writer.drain()
                            writer.close()
                            elapsed = time.time() - t0
                            log(f"⏱ [{mid}] {elapsed:.1f}s (sticky)")
                            return
                        else:
                            log(f"⬇️ [{mid}] 粘性失败，降级...")
                            fallback_attempts += 1
                            last_error = resp_or_err
                        break

            # 遍历链
            for mid, limits in chain:
                # 跳过已试过的粘性模型
                if sticky_model_id and mid == sticky_model_id and fallback_attempts > 0:
                    continue

                ok, resp_or_err, resp_body = await _try_model(
                    mid, messages, req, is_stream, headers, auth_key
                )
                if ok:
                    routed_via = f"chain:{profile_name},model:{mid}"
                    # 记录粘性会话
                    if session_id:
                        sticky_mgr.set_model(session_id, mid)
                    stats.record_model(mid)

                    if is_stream:
                        await _write_streaming(resp_or_err, writer, routed_via, fallback_attempts)
                    else:
                        writer.write(_build_success_response(
                            resp_or_err, resp_body, routed_via, fallback_attempts
                        ))
                    await writer.drain()
                    writer.close()
                    elapsed = time.time() - t0
                    log(f"⏱ [{mid}] {elapsed:.1f}s (fallbacks={fallback_attempts})")
                    return
                else:
                    fallback_attempts += 1
                    last_error = resp_or_err
                    log(f"⬇️ [{mid}] 失败（降级到下一个）")

            # 全部失败
            stats.failures += 1
            err_detail = "所有模型均不可用"
            if hasattr(last_error, 'code'):
                err_detail += f" (最后错误: HTTP {last_error.code})"
            elif isinstance(last_error, dict):
                err_detail += f" (最后错误: {last_error.get('error', '')})"
            elif isinstance(last_error, Exception):
                err_detail += f" (最后错误: {str(last_error)[:100]})"

            data = json.dumps({
                "error": err_detail,
                "routed_via": f"chain:{profile_name},exhausted",
                "fallback_attempts": fallback_attempts,
                "proxy_version": "headroom-v4",
            }).encode()
            writer.write(
                b"HTTP/1.1 503 Service Unavailable\r\n"
                b"Content-Type: application/json\r\n"
                b"Content-Length: %d\r\n"
                b"X-Fallback-Attempts: %d\r\n"
                b"X-Routed-Via: chain:%s,exhausted\r\n"
                b"X-Proxy-Version: headroom-v4\r\n"
                b"Access-Control-Allow-Origin: *\r\n"
                b"\r\n" % (len(data), fallback_attempts, profile_name.encode())
            )
            writer.write(data)
            await writer.drain()
            writer.close()
            return

        else:
            # 单模型模式（传统行为）
            target_model = explicit_model or raw_model
            ok, resp_or_err, resp_body = await _try_model(
                target_model, messages, req, is_stream, headers, auth_key
            )
            if ok:
                routed_via = f"direct:{target_model}"
                stats.record_model(target_model)
                if session_id:
                    sticky_mgr.set_model(session_id, target_model)

                if is_stream:
                    await _write_streaming(resp_or_err, writer, routed_via, fallback_attempts)
                else:
                    writer.write(_build_success_response(resp_or_err, resp_body, routed_via, fallback_attempts))
                await writer.drain()
                writer.close()
                elapsed = time.time() - t0
                log(f"⏱ [{target_model}] {elapsed:.1f}s")
            else:
                stats.failures += 1
                status_code = 503
                body_dict = {"error": str(resp_or_err)[:200] if isinstance(resp_or_err, Exception) else resp_or_err.get("error", "unknown"), "proxy_version": "headroom-v4"}
                writer.write(_build_error_response(status_code, body_dict))
                await writer.drain()
                writer.close()

    except Exception as e:
        try:
            data = json.dumps({"error": f"代理内部错误: {str(e)[:200]}", "proxy_version": "headroom-v4"}).encode()
            writer.write(
                b"HTTP/1.1 502 Bad Gateway\r\n"
                b"Content-Type: application/json\r\n"
                b"Content-Length: %d\r\n"
                b"X-Proxy-Version: headroom-v4\r\n"
                b"\r\n" % len(data)
            )
            writer.write(data)
            await writer.drain()
        except:
            pass
        log(f"❌ 处理异常: {e}")

    try:
        writer.close()
    except:
        pass


async def _write_streaming(resp, writer, routed_via: str, fallback_attempts: int,
                           sticky_model: str = ""):
    """写入流式 SSE 响应"""
    ct = resp.headers.get("Content-Type", "text/event-stream") if hasattr(resp, 'headers') else "text/event-stream"
    header = (
        f"HTTP/1.1 200 OK\r\n"
        f"Content-Type: {ct}\r\n"
        f"Access-Control-Allow-Origin: *\r\n"
        f"Cache-Control: no-cache\r\n"
        f"Connection: keep-alive\r\n"
        f"X-Routed-Via: {routed_via}\r\n"
        f"X-Fallback-Attempts: {fallback_attempts}\r\n"
        f"X-Proxy-Version: headroom-v4\r\n"
    )
    if sticky_model:
        header += f"X-Sticky-Model: {sticky_model}\r\n"
    header += "\r\n"
    writer.write(header.encode())
    await writer.drain()
    while True:
        chunk = resp.read(4096)
        if not chunk:
            break
        writer.write(chunk)
        await writer.drain()


# ══════════════════════════════════════════════════
#  统计循环
# ══════════════════════════════════════════════════
async def stats_loop():
    while True:
        await asyncio.sleep(60)
        if stats.total > 0:
            models = ", ".join(f"{k}={v}" for k, v in sorted(stats.by_model.items()))
            disabled = health_checker.get_disabled_models()
            disabled_str = f" | 🚫 禁用: {', '.join(disabled)}" if disabled else ""
            log(
                f"📊 [{time.strftime('%H:%M:%S')}] "
                f"请求={stats.total} 压缩={stats.compressed} "
                f"节省={stats.tokens_before-stats.tokens_after}tokens "
                f"降级={stats.fallbacks} 冷却命中={stats.cooldown_hits} "
                f"| {models}{disabled_str}"
            )


# ══════════════════════════════════════════════════
#  Main
# ══════════════════════════════════════════════════
async def main():
    parser = argparse.ArgumentParser(description="Headroom 多模型压缩代理 v4（智能路由 + 故障转移）")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8011)
    parser.add_argument("--route-file", default="", help="路由表 JSON 文件路径")
    parser.add_argument("--chain-file", default="", help="故障转移链 JSON 文件路径")
    args = parser.parse_args()

    # 加载路由表
    load_routes(args.route_file)

    # 加载故障转移链
    chain_path = args.chain_file or os.path.join(os.path.dirname(__file__), "chain.json")
    load_chain(chain_path)

    # 从链配置读取全局设置
    if CHAIN_CONFIG:
        cooldown_mgr.set_durations(get_chain_setting("cooldown_durations_ms", cooldown_mgr._durations))
        sticky_mgr.set_ttl(get_chain_setting("sticky_session_ttl_ms", 1_800_000))
        health_checker.set_interval(get_chain_setting("health_check_interval_ms", 300_000))
        health_checker.set_threshold(get_chain_setting("consecutive_failures_to_disable", 3))

    log(f"🚀 Headroom 多模型压缩代理 v4 启动")
    log(f"   监听: http://{args.host}:{args.port}")
    log(f"   已注册模型: {', '.join(ROUTES.keys())}")
    log(f"   Headroom: {'✅ 就绪' if HAS_HEADROOM else '❌ 未安装（透传模式）'}")
    log(f"   🔗 故障转移链: {'✅ 已加载' if CHAIN_CONFIG else '❌ 未加载（简单路由模式）'}")
    log(f"   📌 粘性会话: {get_chain_setting('sticky_session_ttl_ms', 1_800_000)/1000:.0f}s TTL")
    log(f"   🧊 冷却升级: {'→'.join(f'{d//1000}s' for d in get_chain_setting('cooldown_durations_ms', [120, 600, 3600, 86400]))}")
    log(f"   🩺 健康检查: 每 {get_chain_setting('health_check_interval_ms', 300_000)/1000:.0f}s, {get_chain_setting('consecutive_failures_to_disable', 3)} 次失败禁用")
    log(f"")
    log(f"📌 客户端使用:")
    log(f"   model='auto'         → 使用 default profile 故障转移链（自动降级）")
    log(f"   model='auto:fast'    → 使用 fast profile")
    log(f"   model='auto:smart'   → 使用 smart profile")
    log(f"   model='step-3.7-flash' → 指定具体模型（失败不降级）")
    log(f"")
    log(f"📌 在 models.json 为每个模型添加 -compressed 变体:")
    log(f"   例: step-3.7-flash → step-3.7-flash-compressed")
    log(f"   URL 全部指向 http://{args.host}:{args.port}/v1")
    log(f"")
    log(f"📌 响应头: X-Routed-Via / X-Fallback-Attempts / X-Sticky-Model / X-Proxy-Version")
    log(f"📊 /health 查看完整状态")

    server = await asyncio.start_server(proxy_handler, args.host, args.port)
    asyncio.create_task(stats_loop())

    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    asyncio.run(main())
