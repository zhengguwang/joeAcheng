---
name: xiaohongshu-cdp-fetch
description: '小红书 CDP 数据抓取 — 通过 Chrome DevTools Protocol 直接连接页面 WebSocket，
  抓取创作者平台数据。核心方法已验证可靠（2026-07-23 验证成功）。

  触发词：CDP、数据抓取、小红书数据、抓数据、爬虫、复盘数据、登录态'
trigger_words:
- CDP
- 数据抓取
- 小红书数据
- 抓数据
- 复盘数据
- 登录态
- Chrome 调试
display_name: 小红书CDP数据抓取
display_name_en: XHS CDP Data Fetch
version: 1.0.0
agent_created: true
update_date: '2026-07-23'
change_log:
  - '2026-07-23 v1.0.0: 基于 cdp_direct.py 经验沉淀。关键改进：直接连接页面 WebSocket（不是 Browser WebSocket 中转），通过 HTTP API 获取页面列表'
data_source: "自研 / 2026-07-23 实地验证"
---

# 小红书 CDP 数据抓取 Skill

通过 Chrome DevTools Protocol 抓取小红书创作者平台数据，支持自动化定时任务和手动诊断。

## 核心原理

**关键改进（v1.0.0）**：直接连接**页面的独立 WebSocket**（`ws://localhost:9222/devtools/page/{pageId}`），而不是通过 Browser WebSocket 的 `Target.sendMessageToTarget` 中转。原因：
- Browser WS 的响应通过 `Target.receivedMessageFromTarget` 事件返回，消息 ID 管理复杂易出错
- Page WS 直连时，CDP 命令和响应一一对应，`Runtime.evaluate` 等调用稳定可靠

## 前置条件

1. Chrome 已启动，带以下参数：
   ```
   --remote-debugging-port=9222
   --remote-allow-origins=*
   ```
2. Python `websocket-client` 包已安装（通常已就绪）
3. 小红书已登录（自动化默认使用用户登录态的 Chrome 用户数据）

## 快速使用

### 模式一：完整抓取（自动化/复盘用）

```bash
python scripts/cdp_fetch.py
```

输出：
- 控制台打印：页面状态、登录态、数据摘要
- 文件保存：`{workspace}/xiaohongshu-output/reviews/YYYY-MM-DD-数据快照-direct.json`

快照 JSON 格式：
```json
{
  "统计时间": "2026-07-23",
  "抓取时间": "2026-07-23T17:23:31.251447",
  "数据来源": "Chrome CDP (direct page WS)",
  "当前URL": "https://creator.xiaohongshu.com/new/home",
  "登录状态": "LOGGED_IN",
  "账号封面文本": "...（首页文本，含粉丝数/获赞收藏/7日数据）",
  "笔记管理页文本": "...（含所有笔记标题+小眼睛+互动数据）",
  "page_html": "...（HTML源码前5000字符）"
}
```

### 模式二：诊断模式（检查登录态/页面状态）

```bash
python -c "
import json, urllib.request
# 检查Chrome是否可连接
resp = urllib.request.urlopen('http://localhost:9222/json/version', timeout=5)
v = json.loads(resp.read().decode())
print(f'Browser: {v[\"Browser\"]}')
# 检查小红书页面
pages = json.loads(urllib.request.urlopen('http://localhost:9222/json', timeout=5).read().decode())
xhs = [p for p in pages if 'creator.xiaohongshu.com' in p.get('url','')]
if xhs:
    print(f'✅ 小红书页面已开: {xhs[0][\"title\"]}')
    print(f'   URL: {xhs[0][\"url\"][:80]}')
else:
    print('❌ 未找到小红书页面，请先手动打开')
    print('   或运行: python scripts/cdp_fetch.py (会自动创建页面)')
"
```

### 模式三：降级模式（CDP 不可用时）

当 CDP 连接失败时，执行 P1 降级：
1. 使用最近一次成功抓取的数据快照作为基线
2. 数据快照标注"基线来源"和"基线日期"
3. 复盘报告标注"P1 降级"
4. 提醒用户 Chrome 重新登录

## Chrome 启动脚本

### PowerShell（推荐 — 用默认用户数据，保留登录态）
```powershell
# 先关闭已运行的 Chrome
Get-Process chrome -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 3

# 删除锁文件避免冲突
$lockFiles = @(
    "$env:LOCALAPPDATA\Google\Chrome\User Data\SingletonLock",
    "$env:LOCALAPPDATA\Google\Chrome\User Data\SingletonSocket"
)
foreach ($f in $lockFiles) { if (Test-Path $f) { Remove-Item $f -Force } }

# 启动 Chrome CDP（使用默认用户数据 = 保留小红书登录态）
Start-Process -FilePath "D:\Program Files\Chrome\App\chrome.exe" -ArgumentList `
    "--remote-debugging-port=9222","--remote-allow-origins=*","--no-first-run","--no-default-browser-check"
Start-Sleep -Seconds 12
```

### Bash（Git Bash）
```bash
"D:\Program Files\Chrome\App\chrome.exe" --remote-debugging-port=9222 --remote-allow-origins=* --no-first-run 2>/dev/null &
sleep 12
```

## 自动化集成

在自动化任务的 prompt 中引用本 skill：
```
1. 加载 xiaohongshu-cdp-fetch skill
2. 运行 cdp_fetch.py 抓取数据
3. 分析快照 JSON → 写复盘报告
4. 决策下一帖 → 生成内容
```

## 错误处理

| 异常 | 原因 | 处理 |
|------|------|------|
| `urllib.error.URLError` | Chrome 未启动或端口不对 | 先启动 Chrome CDP |
| `websocket._exceptions.WebSocketBadStatusException 403` | 缺少 `--remote-allow-origins=*` | 重启 Chrome 加参数 |
| `Runtime.evaluate` 返回 None 或 empty | 页面未加载完成 | 增加 sleep 时间 / 重试 |
| 笔记管理页文本不含笔记数据 | 页面未登录或加载不完整 | 检查登录态，增加滚动次数 |

## 核心 CDP 命令参考

| 用途 | 方法 | 说明 |
|------|------|------|
| 获取浏览器信息 | `GET /json/version` | WebSocket URL、版本 |
| 获取页面列表 | `GET /json` | 所有可调试页面 |
| 创建新页面 | `GET /json/new?{url}` | 打开指定 URL |
| 导航 | `Page.navigate` | 跳转页面 |
| 执行 JS | `Runtime.evaluate` | 获取 DOM/文本 |
| 滚动 | `Runtime.evaluate("window.scrollTo(0, document.body.scrollHeight)")` | 加载更多内容 |

## 文件结构

```
skills/xiaohongshu-cdp-fetch/
├── SKILL.md              ← 本文件
└── scripts/
    └── cdp_fetch.py      ← CDP 抓取脚本（直接页面 WS）
```
