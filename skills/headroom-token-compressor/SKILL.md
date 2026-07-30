---
name: headroom-token-compressor
version: 4.0.0
description: '**版本**: v4.0  '
trigger_words:
- headroom
- token
- compressor
- API接口
- API
agent_created: false
update_date: '2026-06-30'
data_source: headroom-token-compressor | 2026-06-30
---

# Headroom Token 压缩 Skill

> **版本**: v1.0  
> **创建日期**: 2026-06-22  
> **状态**: ACTIVE  
> **依赖**: headroom-ai >= 0.27.0, openai SDK

---

## 功能概述

本 Skill 封装 **Headroom AI** 的智能 Token 压缩能力，在 LLM API 调用前自动压缩工具输出、日志、文件和 RAG 块，**减少 60-95% 的 token 消耗**，同时保持答案质量不变。

---

## 核心特性

- ✅ **智能内容识别**：自动识别 SQL、日志、Markdown、代码、JSON 等格式
- ✅ **多模型兼容**：支持 OpenAI、阶跃星辰、DeepSeek、Anthropic 等
- ✅ **三种部署模式**：Library（库）、Proxy（代理）、MCP Server
- ✅ **前缀缓存安全**：实时区域压缩 + Read 成熟机制
- ✅ **零配置启动**：自动检测环境，开箱即用
- ✅ **智能故障转移** — 按优先级链自动降级，模型失败后尝试下一个（移植自 FreeLLMAPI）
- ✅ **粘性会话** — 同一对话 30 分钟内保持使用同一模型，避免模型切换导致输出不一致
- ✅ **升级式冷却** — 429/5xx 后冷却时间递增（2min → 10min → 1h → 24h）
- ✅ **速率限制器** — RPM/RPD/TPM/TPD 滑动窗口计数器
- ✅ **健康检查** — 每5分钟主动探测，连续失败3次自动禁用模型
- ✅ **链路追踪** — 响应头 X-Routed-Via / X-Fallback-Attempts / X-Sticky-Model

---

## 快速开始

### 1. 环境变量配置

创建 `.env` 文件或设置环境变量：

```bash
# 阶跃星辰配置（推荐）
OPENAI_API_KEY=your-stepfun-api-key
OPENAI_API_BASE=https://api.stepfun.com/v1
LLM_MODEL=step-3.7-flash

# 或 DeepSeek 配置
OPENAI_API_KEY=your-deepseek-api-key
OPENAI_API_BASE=https://api.deepseek.com/v1
LLM_MODEL=deepseek-chat

# 或 OpenAI 配置
OPENAI_API_KEY=your-openai-api-key
LLM_MODEL=gpt-4o
```

### 2. Python 库调用（最简方式）

```python
import os
os.environ['OPENAI_API_KEY'] = 'your-api-key'
os.environ['OPENAI_API_BASE'] = 'https://api.stepfun.com/v1'

from headroom import compress, CompressConfig

# 准备消息
messages = [
    {"role": "system", "content": "你是一个 helpful 的助手。"},
    {"role": "user", "content": "（很长的文本内容...）"}
]

# 压缩配置
config = CompressConfig(
    compress_user_messages=True,  # 压缩用户消息
    target_ratio=0.5,             # 目标压缩到 50%
    protect_recent=1,             # 保护最近 1 条消息
)

# 执行压缩
result = compress(
    messages=messages,
    model="step-3.7-flash",
    model_limit=200000,
    config=config
)

# 获取压缩后的消息
compressed_messages = result.messages
print(f"原始 token: {result.metrics.original_tokens}")
print(f"压缩后 token: {result.metrics.compressed_tokens}")
print(f"节省: {(1 - result.metrics.compressed_tokens/result.metrics.original_tokens)*100:.1f}%")
```

### 3. MCP Server 模式（推荐用于 WorkBuddy）

```bash
# 启动 MCP 服务器
headroom mcp --port 8080
```

然后在 WorkBuddy 的 MCP 配置中添加：
```json
{
  "mcpServers": {
    "headroom": {
      "command": "headroom",
      "args": ["mcp", "--port", "8080"]
    }
  }
}
```

### 4. Proxy 代理模式（推荐）

```bash
# 启动代理服务器（v4 — 带智能路由 + 故障转移）
python C:\Users\209548\.workbuddy\skills\headroom-token-compressor\scripts\proxy.py \
  --port 8011 \
  --route-file C:\Users\209548\.workbuddy\skills\headroom-token-compressor\scripts\routes.json \
  --chain-file C:\Users\209548\.workbuddy\skills\headroom-token-compressor\scripts\chain.json
```

#### 智能路由使用方式

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://127.0.0.1:8011/v1",
    api_key="your-api-key",  # 代理会按模型路由到对应 API
)

# 方式一：自动路由（使用 default profile 故障转移链）
# 优先 step-3.7-flash，失败自动降级到 qwen3.7-plus → agnes-2.0-flash
resp = client.chat.completions.create(
    model="auto",
    messages=[{"role": "user", "content": "你好！"}],
)
print(f"路由: {resp.headers.get('X-Routed-Via')}")
print(f"降级次数: {resp.headers.get('X-Fallback-Attempts')}")

# 方式二：指定 profile（fast / smart / default）
resp = client.chat.completions.create(
    model="auto:fast",  # 使用 fast profile（agnes 优先）
    messages=[{"role": "user", "content": "快一点！"}],
)

# 方式三：指定具体模型（失败不降级）
resp = client.chat.completions.create(
    model="step-3.7-flash",
    messages=[{"role": "user", "content": "用这个模型"}],
)
```

---

## 压缩配置参考

| 参数 | 说明 | 默认值 | 推荐值 |
|------|------|--------|--------|
| `target_ratio` | 目标压缩比例 | 0.5 | 0.3-0.5 |
| `protect_recent` | 保护最近 N 条消息 | 1 | 1-2 |
| `compress_user_messages` | 压缩用户消息 | True | True |
| `compress_assistant_messages` | 压缩助手消息 | False | True（长对话时） |

---

## 典型压缩效果

| 场景 | 原始 Token | 压缩后 Token | 节省率 |
|------|-----------|-------------|--------|
| 冗余 CSV | 768 | 394 | 48.7% |
| Excel 工作簿 | 1092 | 683 | 37.5% |
| 代码审查输出 | 1750 | 599 | 65.8% |
| 长文本报告 | 1500 | 450 | 70% |
| 平均效果 | - | - | 60-95% |

---

## 与其他 Skill 集成

### 作为 Library 被其他 Skill 调用

其他 Skill 可以直接导入压缩功能：

```python
# 在 Skill 脚本中
import sys
sys.path.insert(0, r'C:\Users\209548\.workbuddy\skills\headroom-token-compressor\scripts')
from compress import TokenCompressor

compressor = TokenCompressor(
    model="step-3.7-flash",
    target_ratio=0.5,
)

# 压缩工具输出
result = compressor.compress_text(tool_output_text)
if result["success"]:
    compressed_output = result["compressed_text"]
```

### 作为 MCP Server 被 WorkBuddy 调用

启动 MCP 服务器后，WorkBuddy 可以通过 MCP 协议调用：

```bash
# 启动
python C:\Users\209548\.workbuddy\skills\headroom-token-compressor\scripts\compress.py mcp
```

### 在 Skill 调用链中自动压缩

在 Skill 的执行流程中插入压缩步骤：

```python
# 1. 执行工具获取原始输出
raw_output = execute_tool(tool_name, args)

# 2. 压缩输出
compressor = TokenCompressor()
result = compressor.compress_text(raw_output)

# 3. 将压缩后的输出传递给 LLM
if result["success"]:
    llm_input = result["compressed_text"]
else:
    llm_input = raw_output  # fallback
```

### 与 AI 巡检系统集成

在生成巡检报告前压缩：

```python
from compress import TokenCompressor

compressor = TokenCompressor(model="step-3.7-flash")

# 压缩 SQL 查询结果
sql_result = compressor.compress_sql_output(sql_text)

# 压缩日志
log_result = compressor.compress_log_file(log_text)

# 压缩最终报告
report_result = compressor.compress_text(report_text, aggressive=True)
```

### 与对话历史压缩集成

在对话历史过长时自动压缩：

```python
def maybe_compress_history(messages: list, threshold: int = 100000) -> list:
    """当对话历史超过阈值时自动压缩"""
    total_chars = sum(len(m["content"]) for m in messages)
    if total_chars > threshold:
        compressor = TokenCompressor()
        result = compressor.compress_messages(messages)
        if result["success"]:
            return result["compressed_messages"]
    return messages
```

### 在 WorkBuddy 中配置为默认压缩

在 WorkBuddy 配置中添加自动压缩钩子：

```yaml
# .workbuddy/config.yaml
compression:
  enabled: true
  skill: headroom-token-compressor
  threshold: 50000  # 超过 50k token 自动压缩
  target_ratio: 0.5
  model: step-3.7-flash
  exclude_tools:
    - read_file  # 读取文件不压缩
    - bash      # 命令输出不压缩
  compress_tools:
    - web_search
    - database_query
    - api_call
```

---

## 故障排查

### 1. 压缩率为 0%

**原因**：未配置有效的 LLM API Key 或模型不可用

**解决**：
```bash
# 检查环境变量
echo $OPENAI_API_KEY
echo $OPENAI_API_BASE

# 测试 API 连接
curl -H "Authorization: Bearer $OPENAI_API_KEY" \
     $OPENAI_API_BASE/models
```

### 2. 中文乱码

**原因**：Windows 控制台编码问题

**解决**：脚本已自动处理 UTF-8 编码，如果仍有问题：
```python
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
```

### 3. 压缩速度慢

**原因**：网络延迟或模型响应慢

**解决**：
- 使用 `step-3.7-flash` 或 `deepseek-v4-flash` 等快速模型
- 减少文本长度，只压缩必要的长文本
- 启用本地缓存

### 4. ImportError: cannot import name 'compress'

**原因**：安装了错误的 headroom 包

**解决**：
```bash
# 卸载旧包
pip uninstall headroom -y

# 安装正确包
pip install headroom-ai
```

---

## 更新日志

### v4 (2026-06-30) — 智能路由 + 故障转移
- 从 FreeLLMAPI 移植 6 个核心设计模式：
  - ✅ **故障转移链** — `chain.json` 配置多模型优先级，自动降级
  - ✅ **粘性会话** — 消息内容哈希作为 session_id，30min 内同模型
  - ✅ **升级式冷却** — 2min→10min→1h→24h 递增冷却
  - ✅ **速率限制** — 滑动窗口 RPM/RPD/TPM/TPD 计数器
  - ✅ **健康检查** — 5min 间隔，连续 N 次失败自动禁用
  - ✅ **链路追踪** — 响应头 X-Routed-Via / X-Fallback-Attempts
- 客户端支持 `model="auto"` / `model="auto:profile"` / `model="model-id"` 三种模式
- `/health` 端点升级，展示完整运行时状态
- 新增 `chain.json` 配置文件，支持多路由 profile

### v1.0 (2026-06-22)
- 初始版本
- 封装 headroom-ai 0.27.0
- 支持 Library / Proxy / MCP Server 三种模式
- 已验证阶跃星辰 Step 3.7 兼容性
- 提供 compress_text / compress_messages / compress_sql_output / compress_log_file 四种接口

---

## 参考资源

- [Headroom GitHub](https://github.com/chopratejas/headroom)
- [阶跃星辰 API 文档](https://platform.stepfun.com/docs/zh/guides/developer/openai)
- [DeepSeek API 文档](https://platform.deepseek.com/docs)

---

## 架构参考：FreeLLMAPI 设计模式

本 Skill 的 v4 代理（proxy.py）从 [FreeLLMAPI](https://github.com/tashfeenahmed/freellmapi) 移植了以下核心设计模式：

### 1. 故障转移链 (`router.ts`)
```
请求 → 模型A（优先级1）→ 失败(429/5xx) → 冷却 → 模型B（优先级2）→ 成功 ✅
```
- `chain.json` 定义优先级链各 profile
- 每个模型有自己的 RPM/RPD/TPM/TPD 限流配置
- 支持 `model="auto:profile"` 选择不同策略

### 2. 升级式冷却 (`ratelimit.ts`)
| 连续失败次数 | 冷却时长 |
|------------|---------|
| 1 | 2 分钟 |
| 2 | 10 分钟 |
| 3 | 1 小时 |
| 4+ | 24 小时 |

- 成功请求降低冷却等级（递减计数器）
- 避免因临时限流永久禁用模型

### 3. 粘性会话
- 同一条消息序列的前 3 条内容哈希作为 session_id
- 30 分钟内保持同一模型（可配置）
- 避免模型切换导致的"幻觉"差异和输出风格不一致

### 4. 健康检查 (`health.ts`)
- 每 5 分钟检查各 API Key 状态
- 连续 3 次失败自动禁用该模型 1 小时
- 不混用传输错误（DNS/超时）与认证错误（401/403）

### 5. 速率限制器
- 滑动窗口计数器：RPM（1分钟）、RPD（1天）
- 可选 SQLite 持久化（避免进程重启丢失计数）
- 压缩后二次检查 token 使用量

### 6. 链路追踪
```
响应头:
  X-Routed-Via: chain:default,model:step-3.7-flash
  X-Fallback-Attempts: 2
  X-Sticky-Model: step-3.7-flash
  X-Proxy-Version: headroom-v4
```
- 每个响应标明实际使用的模型和降级次数
- 便于排查 API 调用链路问题

MIT License - 与 Headroom 保持一致