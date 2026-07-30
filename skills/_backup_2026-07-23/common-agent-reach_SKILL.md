---
name: agent-reach
version: 1.0.0
description: 安装和配置互联网平台 CLI 工具（Twitter/Reddit/YouTube/GitHub/小红书/B站等）
author: Panniantong
trigger_words:
- agent-reach
- 安装互联网能力
- twitter
- reddit
- github
agent_created: false
update_date: '2026-06-30'
data_source: common-agent-reach | 2026-06-30
---

# Agent Reach — 给 AI Agent 一键装上互联网能力

## 概述

Agent Reach 是一个脚手架工具，帮你安装和配置多个互联网平台的 CLI 工具，让 AI Agent 能够读取 Twitter、Reddit、YouTube、GitHub、小红书、B站等平台的内容。

## 安装

### 一键安装

```
帮我安装 Agent Reach：https://raw.githubusercontent.com/Panniantong/agent-reach/main/docs/install.md
```

### 安全模式安装（不自动修改系统）

```
帮我安装 Agent Reach（安全模式）：https://raw.githubusercontent.com/Panniantong/agent-reach/main/docs/install.md
安装时使用 --safe 参数
```

### 安装命令

```bash
# 推荐：pipx（最省心）
pipx install https://github.com/Panniantong/agent-reach/archive/main.zip
agent-reach install --env=auto

# 安全模式
agent-reach install --env=auto --safe

# 预览操作
agent-reach install --env=auto --dry-run

# 安装指定渠道
agent-reach install --env=auto --channels=twitter,weibo
agent-reach install --env=auto --channels=all
```

### 卸载

```bash
agent-reach uninstall
agent-reach uninstall --dry-run          # 只预览
agent-reach uninstall --keep-config      # 保留配置
pip uninstall agent-reach                # 卸载 Python 包
```

## 支持的平台

| 平台 | 是否需要配置 | 说明 |
|------|-------------|------|
| 🌐 网页 | 无需配置 | Jina Reader 读取任意网页 |
| 📺 YouTube | 无需配置 | 字幕提取 + 视频搜索（yt-dlp） |
| 📡 RSS | 无需配置 | 阅读任意 RSS/Atom 源 |
| 🔍 全网搜索 | 自动配置 | Exa 语义搜索（MCP 接入，免费） |
| 📦 GitHub | 基本可用 | 读公开仓库（gh CLI） |
| 🐦 Twitter/X | 需 Cookie | 搜索推文、浏览时间线（twitter-cli） |
| 📺 B站 | 基本可用 | 本地字幕提取，服务器需代理 |
| 📖 Reddit | 需 Cookie | 搜索 + 读帖子（rdt-cli） |
| 📕 小红书 | 需登录 | xhs-cli，无需 Docker |
| 🎵 抖音 | 自动配置 | 视频解析 + 无水印下载 |
| 💼 LinkedIn | 需浏览器登录 | Profile 详情、职位搜索 |
| 💬 微信公众号 | 无需配置 | 搜索 + 阅读（Exa） |
| 📰 微博 | 无需配置 | 热搜、搜索、用户动态 |
| 💻 V2EX | 无需配置 | 热门帖子、节点帖子 |
| 📈 雪球 | 需 Cookie | 股票行情、热门帖子 |
| 🎙️ 小宇宙播客 | 需 Groq Key | 音频转文字（免费） |

## 配置

### 检查状态

```bash
agent-reach doctor    # 查看所有渠道状态
agent-reach watch     # 健康检查 + 更新检测
```

### Twitter 配置（Cookie 登录）

```bash
# 方法一：从浏览器自动提取
agent-reach configure --from-browser chrome

# 方法二：手动导入 Cookie-Editor 导出的 Cookie
agent-reach configure twitter-cookies "PASTED_COOKIE_STRING"
```

### Reddit 配置

```bash
pipx install rdt-cli
rdt login    # 自动从浏览器提取 Cookie
agent-reach configure proxy http://user:pass@ip:port    # 服务器用户需要代理
```

### 小红书配置

```bash
pipx install xiaohongshu-cli
xhs login    # 自动从浏览器提取 Cookie
```

### 雪球配置

```bash
agent-reach configure --from-browser chrome
```

### 小宇宙播客配置

```bash
# 需要免费 Groq API Key
agent-reach configure groq-key gsk_xxxxx
```

### 抖音配置

```bash
pip install douyin-mcp-server
# 启动 HTTP 服务
cd ~/.agent-reach/tools && git clone https://github.com/yzfly/douyin-mcp-server.git
cd douyin-mcp-server && uv sync && uv run python run_http.py
mcporter config add douyin http://localhost:18070/mcp
```

### 代理配置（服务器用户）

```bash
agent-reach configure proxy http://user:pass@ip:port
```

## 使用方式

### 读网页

```bash
curl -s "https://r.jina.ai/URL"
```

### Twitter

```bash
twitter search "关键词" -n 10       # 搜索推文
twitter tweet URL                   # 读单条推文
```

### YouTube

```bash
yt-dlp --dump-json URL              # 提取视频元数据
yt-dlp --write-sub --skip-download URL    # 提取字幕
```

### Reddit

```bash
rdt search "关键词"                  # 搜索帖子
rdt read POST_ID                     # 读帖子全文和评论
```

### GitHub

```bash
gh search repos "LLM framework"      # 搜索仓库
gh repo view owner/repo              # 查看仓库
```

### 小红书

```bash
xhs search "关键词"                   # 搜索笔记
xhs read NOTE_ID                     # 阅读笔记详情
```

### 抖音

```bash
mcporter call 'douyin.parse_douyin_video_info(share_link: "分享链接")'
mcporter call 'douyin.get_douyin_download_link(share_link: "分享链接")'
```

### 全网搜索（Exa）

```bash
mcporter call 'exa.web_search_exa(...)'
```

### 微博

```bash
mcporter call 'weibo.get_trendings(limit: 10)'
```

### 微信公众号

```bash
# 通过 Exa 搜索 + 阅读，无需额外配置
```

### 小宇宙播客

```bash
bash ~/.agent-reach/tools/xiaoyuzhou/transcribe.sh https://www.xiaoyuzhoufm.com/episode/xxxxx
```

## 目录结构

所有 Agent Reach 相关文件放在独立目录，不污染工作区：

| 用途 | 目录 |
|------|------|
| 配置 & Token | `~/.agent-reach/` |
| 上游工具 | `~/.agent-reach/tools/` |
| 临时文件 | `/tmp/` |

## 安全提示

- Cookie 只存储在本地 `~/.agent-reach/config.yaml`，权限 600
- 建议使用**专用小号**登录 Twitter、小红书等平台（有封号风险）
- 代码完全开源，随时可审查

## 安装来源

- GitHub: https://github.com/Panniantong/Agent-Reach
- 文档: https://raw.githubusercontent.com/Panniantong/agent-reach/main/docs/install.md
- 更新: https://raw.githubusercontent.com/Panniantong/agent-reach/main/docs/update.md

## 版本

1.0.0 - 基于 Agent Reach 最新版本



---

------

------

## For AI Agents

1. **TODO**: Add key rules for AI agents using this skill
2.