# 各工具接入指南

> 本文档包含 Agnes AI 在各工具中的接入配置方法。按需读取对应章节。

---

## 10. 社区 Skill 接入指南

以下社区资源提供了更丰富的 Agnes AI 集成方式，可根据你的使用场景选择。

### 10.1 Yacey 的 Agnes AI 生成 Skill（推荐 Agent 用户）

**仓库：** https://github.com/Yacey/agnes-ai-generation-skill

**特点：**
- 封装 Agnes 官方文本、图片、视频 API 的标准 Skill
- 支持中文提示词自动翻译为英文（提升视频生成稳定性）
- 提供 Python 脚本直接调用
- 兼容 Codex、Claude Code、OpenClaw、Cursor、Windsurf

**安装方式：**
```bash
# 安装到当前 Agent
npx skills add Yacey/agnes-ai-generation-skill

# 安装到所有支持的 Agent
npx skills add Yacey/agnes-ai-generation-skill --all
```

**配置 API Key：**
```bash
# 临时配置（当前 PowerShell 会话）
$env:AGNES_API_KEY="YOUR_API_KEY"

# Windows 用户级持久配置
[Environment]::SetEnvironmentVariable("AGNES_API_KEY", "YOUR_API_KEY", "User")
```

**使用示例：**
```bash
# 文本生成
python scripts/agnes_api.py text --prompt "Write a product tagline for an AI assistant."

# 文生图
python scripts/agnes_api.py image --prompt "A luminous floating city above a misty canyon at sunrise, cinematic realism" --size 1024x768

# 图生图
python scripts/agnes_api.py image --prompt "Turn the scene into a rainy cyberpunk night" --image https://example.com/input.png

# 文生视频（默认 num_frames=121, frame_rate=24）
python scripts/agnes_api.py video --prompt "A cinematic shot of a cat walking on the beach at sunset" --poll

# 查询视频任务
python scripts/agnes_api.py video-get task_123456
```

**⚠️ 重要提醒：**
- 该 Skill 的视频查询默认使用 `task_id`，但 Agnes 官方已更新为推荐使用 `video_id` 查询
- 如视频排队超过 5 分钟，请检查是否使用了正确的查询方式

---

### 10.2 kangarooking 的免费模型 Skills（推荐 Codex 用户）

**仓库：** https://github.com/kangarooking/agnes-free-model-skills

**特点：**
- 3 个独立 Skill：文本、图片、视频
- 可直接放入 Codex skills 目录使用
- 提供 Python 辅助脚本

**包含 Skill：**

| Skill | 能力 | 触发场景 |
|-------|------|----------|
| `agnes-free-text` | Agnes-2.0-Flash 文本模型，支持 Chat、流式、工具调用 | 用户说"用免费的文本模型""Agnes 文本" |
| `agnes-free-image` | Agnes Image 2.1 Flash 图片模型，支持文生图、图生图 | 用户说"用免费的图片模型""Agnes 图片" |
| `agnes-free-video` | Agnes-Video-V2.0 视频模型，异步任务+轮询+下载 | 用户说"用免费视频模型""Agnes 视频" |

---

### 10.3 16nic 的 ComfyUI 节点（推荐 ComfyUI 用户）

**仓库：** https://github.com/16nic/comfyui-agnes-ai

**特点：**
- ComfyUI 自定义节点插件
- 7 个功能节点，覆盖 Agnes 全模态能力
- 支持 API Key 持久化、画质选择、宽高比选择
- 视频输出支持 ComfyUI 原生 VIDEO 类型

**功能节点：**

| 节点 | 功能 | 模型 |
|------|------|------|
| Agnes API Key Config | 持久化保存 API Key | — |
| Agnes LLM Chat | 文本对话 | agnes-2.0-flash |
| Agnes Image Reverse Prompt | 图像反推提示词 | agnes-2.0-flash (vision) |
| Agnes Image-to-Image | 图生图/编辑（支持多图） | agnes-image-2.1-flash |
| Agnes Text-to-Image | 文生图 | agnes-image-2.1-flash |
| Agnes Image-to-Video | 图生视频（支持多图/关键帧） | agnes-video-v2.0 |
| Agnes Text-to-Video | 文生视频 | agnes-video-v2.0 |

---

## 11. Codex 集成指南

> **区分两个工具：**
> - **Codex++**（Agnes 官方文档推荐）：第三方 GUI 工具，通过管理界面配置供应商
> - **OpenAI Codex CLI**（命令行工具）：OpenAI 官方终端 AI 编程智能体，通过 `~/.codex/config.toml` 配置

### 11.1 Codex++ 配置（Agnes 官方推荐）

**Step 1 — 下载 Codex++**
- 仓库：https://github.com/BigPizzaV3/CodexPlusPlus
- 最新版：https://github.com/BigPizzaV3/CodexPlusPlus/releases/latest

**Step 2 — 添加 Agnes 供应商**

打开"Codex++ 管理工具" → 左侧菜单"供应商配置" → "添加供应商"，填写：

| 配置项 | 填写内容 |
|--------|----------|
| 名称 | Agnes |
| 接入模式 | 纯 API |
| 测试模型 | agnes-2.0-flash |
| Base URL | `https://apihub.agnes-ai.com/v1` |
| Key | 你的 Agnes API Key（sk- 开头） |

**⚠️ 关键注意事项：**
- Key 只填写 `sk-` 开头的密钥，**不要**填写 `Bearer`
- Base URL 只填写到 `/v1`，**不要**填写 `/chat/completions`
- 上游协议必须选择 **Chat Completions**

---

### 11.2 OpenAI Codex CLI 配置（命令行用户）

**Step 1 — 编辑 `~/.codex/config.toml`**

```toml
#:schema https://developers.openai.com/codex/config-schema.json

# 使用 Agnes AI 作为后端
model = "agnes-2.0-flash"
model_provider = "openai"
openai_base_url = "https://apihub.agnes-ai.com/v1"

# 推荐日常配置
sandbox_mode = "workspace-write"
approval_policy = "on-request"
```

**Step 2 — 配置 API Key**

方式 A：环境变量（推荐）
```bash
# macOS / Linux
export OPENAI_API_KEY="YOUR_AGNES_API_KEY"

# Windows PowerShell
$env:OPENAI_API_KEY="YOUR_AGNES_API_KEY"
```

方式 B：认证文件
编辑 `~/.codex/auth.json`：
```json
{
  "OPENAI_API_KEY": "YOUR_AGNES_API_KEY"
}
```

**验证配置：**
```bash
codex doctor
```

---

## 12. OpenClaw 接入指南

> 官方文档：https://agnes-ai.com/doc/cid1

### 12.1 配置步骤

```bash
openclaw config
```

选择：`Local` → `Model` → `Custom Provider`

配置：
```
Provider Type: Custom Provider
API Base URL: https://apihub.agnes-ai.com/v1
API Key: YOUR_API_KEY
Model: agnes-2.0-flash
```

**⚠️ 注意：** API Base URL 只填写到 `/v1`，**不要**填写 `/chat/completions`。

---

## 13. HermesAgents 接入指南

> 官方文档：https://agnes-ai.com/doc/cid2

### 13.1 配置步骤

```bash
hermes config set model.provider custom
hermes config set model.base_url https://apihub.agnes-ai.com/v1
hermes config set model.api_key YOUR_API_KEY
hermes config set model.default agnes-2.0-flash
```

**验证配置：**
配置完成后，运行一个 HermesAgents 任务。如果能正常返回模型响应，说明配置成功。

---

## 14. Claude CLI 接入指南（通过 CC-Switch）

> 官方文档：https://agnes-ai.com/doc/cid3

### 14.1 概述

Claude CLI 是 Anthropic 官方的终端 AI 编程工具。由于 Claude CLI 原生不支持自定义 OpenAI-Compatible API，需要通过 **CC-Switch** 作为代理路由。

**所需工具：**
- Claude CLI（已安装）
- CC-Switch v3.16.1+（下载：https://github.com/farion1231/cc-switch/releases）
- Agnes AI API Key

### 14.2 配置步骤

1. 启动 CC-Switch，在顶部工具栏选择：`Claude CLI`
2. 点击右上角加号，添加新供应商：`Custom Provider`
3. 填写配置：
   - API Key：你的 Agnes API Key（sk- 开头）
   - 请求地址：`https://apihub.agnes-ai.com/v1`
   - API 格式：`OpenAI Chat Completions`
4. 点击"获取模型列表"，确认可正常连接
5. 模型映射：将 Claude 模型映射到 `agnes-2.0-flash`
6. 保存并启用

**⚠️ 重要：** 为避免不兼容参数，建议在自定义参数中加入：
```json
{
  "allowed_openai_params": ["thinking", "context_management"],
  "litellm_settings": { "drop_params": true }
}
```

---

## 15. Claude Desktop 接入指南（通过 CC-Switch）

> 官方文档：https://agnes-ai.com/doc/cid4

### 15.1 配置步骤

1. 启动 CC-Switch，在顶部切换到：`Claude Desktop` 或 `ClaudeCode Desktop`
2. 添加新供应商：`Custom Provider`
3. 填写配置：
   - API Key：你的 Agnes API Key
   - 请求地址：`https://apihub.agnes-ai.com/v1`
   - API 格式：`OpenAI Chat Completions`
4. 开启"模型映射"功能，点击"获取模型列表"
5. 配置模型映射：将 Claude 模型映射到 `agnes-2.0-flash`
6. 保存后，进入 CC-Switch 设置 → `Route` → 打开本地路由开关
7. 启用 Claude 路由，返回供应商列表，启用 Agnes Provider

---

## 16. WorkBuddy 接入指南

> 官方文档：https://agnes-ai.com/doc/cid5

### 16.1 文本模型配置步骤

1. 访问 https://platform.agnes-ai.com 获取 API Key
2. 打开 WorkBuddy，点击：`Auto` → `配置自定义模型`
3. 选择：`其他` 或 `Custom`
4. 填写：
   - Provider：Custom
   - API Base URL：`https://apihub.agnes-ai.com/v1`
   - API Key：你的 Agnes API Key
   - Model Name：`agnes-2.0-flash`
5. 保存后，在 WorkBuddy 对话界面中选择：`agnes-2.0-flash`
6. 发起测试对话："你好，请介绍一下你自己。"

### 16.2 图像和视频模型配置（通过 Skill）

Agnes 的图像和视频模型可以通过创建 Skill 的方式在 WorkBuddy 中使用。

**创建 Skill 的提示词：**
```
我想要使用 Agnes Image 2.0 模型生图生视频，访问它的 API 平台 https://agnes-ai.com/doc/overview，并将它打包成一份 Skill。
```

---

## 17. Cherry Studio 接入指南

> 官方文档：https://agnes-ai.com/doc/cid6

### 17.1 文本模型配置步骤

1. 打开 Cherry Studio 的 API 服务商或模型设置页面，点击：`添加提供商`
2. 提供商类型选择：`OpenAI`（或支持 OpenAI-Compatible API 的自定义类型）
3. 填写配置：
   - 提供商名称：`Agnes` 或 `Agnes AI`
   - API Key：你的 Agnes API Key（sk- 开头）
   - API 地址：`https://apihub.agnes-ai.com/v1`
4. 点击"获取模型列表"，选择：`agnes-2.0-flash`
5. 保存后，在 Cherry Studio 中新建对话框，选择 `agnes-2.0-flash`，发送测试消息

### 17.2 图像和视频模型使用方式

Cherry Studio 中，图像和视频模型建议通过**创建技能并绑定智能体**的方式使用。

---

## 18. Opencode 接入指南

> 官方文档：https://agnes-ai.com/doc/cid7

### 18.1 推荐配置参数

如果 Opencode 支持 OpenAI-Compatible API，可以使用以下配置：

| 配置项 | 填写内容 |
|--------|----------|
| Provider Type | `OpenAI-Compatible` |
| API Base URL | `https://apihub.agnes-ai.com/v1` |
| API Key | 你的 Agnes API Key |
| Model | `agnes-2.0-flash` |

**⚠️ 注意：** API Base URL 通常以 `/v1` 结尾，**正确：** `https://apihub.agnes-ai.com/v1`，**不推荐：** `https://apihub.agnes-ai.com/v1/chat/completions`

---

> Agnes AI，让世界级 AI 属于每一个人。
