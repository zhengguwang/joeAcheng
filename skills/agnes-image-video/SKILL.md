---
name: agnes-image-video
description: 调用 Agnes Image 2.1 Flash（文生图/图生图）和 Agnes Video V2.0（文生视频/图生视频）。当用户需要
  AI 生成图片或视频时使用。
trigger_words:
- 生成图片
- 图片生成
- 生成图像
- AI画图
- 生成视频
- 生视频
- AI生成视频
- 图生视频
version: 1.0.0
agent_created: true
update_date: '2026-06-30'
data_source: Agnes AI API 官方文档
last_verified: '2026-06-18'
---

# Agnes Image & Video 生成技能

调用 Agnes AI 的非对话模型（Image 2.1 Flash / Video V2.0），支持文生图、图生图、文生视频、图生视频。

## 能力概览

| 能力 | 命令 | 说明 |
|------|------|------|
| 文生图 | `agnes-gen.py image "prompt"` | 文本生成图片 |
| 图生图 | `agnes-gen.py image "prompt" --image PATH` | 图片 + 文本生成新图片 |
| 文生视频 | `agnes-gen.py video "prompt"` | 文本生成视频（异步，最长等 10 分钟）|
| 图生视频 | `agnes-gen.py video "prompt" --image PATH` | 图片 + 文本生成视频 |
| 查询视频状态 | `agnes-gen.py video-status --video-id ID` | 超时后手动查询结果 |

---

## 配置 API Key

脚本中的 `AGNES_API_KEY` 变量需要填入你的 Agnes API Key。

**方式一（推荐）：环境变量**
```bash
export AGNES_API_KEY="sk-你的key"
```

**方式二：直接编辑脚本**
打开 `~/.workbuddy/skills/agnes-image-video/scripts/agnes-gen.py`，将第 17 行的 `REPLACE_WITH_YOUR_KEY` 替换为你的 API Key。

---

## Agent 执行规范

### 超时与异步处理（关键！）

视频生成是**异步任务**，Agnes API 会先返回一个 `task_id`，需要轮询查询结果。

脚本**内置轮询机制**：
- 每 `VIDEO_POLL_INTERVAL`（默认 10 秒）查询一次状态
- 最多等待 `VIDEO_MAX_WAIT`（默认 600 秒 = 10 分钟）
- **如果 10 分钟内完成**：自动下载视频到本地，输出 `status: success`
- **如果超时**：输出 `status: timeout` 和 `task_id`，Agent 应告知用户稍后使用 `video-status` 命令查询结果

**Agent 禁止事项**：
- ❌ 禁止在脚本外添加 `sleep` 重试逻辑
- ❌ 禁止超时后重新提交相同任务（会创建重复任务）
- ✅ 超时后告知用户 `video_id`，并提供查询命令

### 执行步骤

#### 文生图 / 图生图

```bash
python3 ~/.workbuddy/skills/agnes-image-video/scripts/agnes-gen.py image "一条巨龙在夕阳下飞过山脉，电影级画质" --output generated.png
```

#### 文生视频（最常用）

```bash
python3 ~/.workbuddy/skills/agnes-image-video/scripts/agnes-gen.py video "黄昏时分，一列复古蒸汽火车穿过被雪覆盖的森林，蒸汽从烟囱袅袅升起，镜头缓慢跟随" --output generated.mp4
```

#### 图生视频

```bash
python3 ~/.workbuddy/skills/agnes-image-video/scripts/agnes-gen.py video "让这张照片里的人挥手" --image photo.jpg --output generated.mp4
```

#### 超时后查询状态

```bash
python3 ~/.workbuddy/skills/agnes-image-video/scripts/agnes-gen.py video-status --task-id <task_id> --output generated.mp4
```

### 输出处理

脚本输出为 JSON（stdout），日志输出到 stderr。

**成功时**：
```json
{
  "status": "success",
  "local_path": "/abs/path/to/generated.mp4",
  "remote_url": "https://...",
  "video_id": "abc123"
}
```

**超时（仍在处理中）**：
```json
{
  "status": "timeout",
  "video_id": "abc123",
  "message": "任务仍在后台处理，请稍后使用 video-status 命令查询"
}
```

**失败后查询**：
```json
{
  "status": "processing",
  "video_id": "abc123"
}
```

### 产物展示

生成成功后，Agent **必须**：
1. 使用 `present_files` 工具展示本地文件（图片或视频）
2. 告知用户文件路径
3. 如果视频生成超时，告知用户 `video_id` 和查询命令

---

## 参数参考

### 图片生成

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `prompt` | 必填 | 提示词，支持中英文 |
| `--image` | 无 | 输入图片路径（图生图）|
| `--output` | 自动生成 | 输出图片路径 |
| `--aspect-ratio` | `16:9` | 宽高比（`1:1`/`4:3`/`16:9`/`9:16`）|
| `--max-wait` | 120 | 最大等待时间（秒），同步 API 通常 < 30s |

### 视频生成

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `prompt` | 必填 | 提示词，建议包含镜头描述 |
| `--image` | 无 | 输入图片路径（图生视频）|
| `--output` | 自动生成 | 输出视频路径（`.mp4`）|
| `--height` | 768 | 视频高度（像素）|
| `--width` | 1152 | 视频宽度（像素）|
| `--num-frames` | 121 | 帧数，**必须是 8k+1**（如 9/17/25/33/41/49/57/65/73/81/89/97/105/113/121），脚本会自动调整到最接近的合法值 |
| `--frame-rate` | 24 | 帧率 |
| `--max-wait` | 600 | 最大等待时间（秒），默认 10 分钟 |
| `--poll-interval` | 10 | 轮询间隔（秒）|

---

## 常见问题

**Q：视频生成一直超时？**
A：Agnes Video V2.0 的生成时间取决于队列和视频长度，复杂视频可能需要 5-10 分钟。脚本默认等 10 分钟，如果还不够，可以加大 `--max-wait` 参数（如 `--max-wait 900` = 15 分钟）。

**Q：图片生成失败，报错 400？**
A：检查 `prompt` 是否包含不支持的内容（如违规内容），或 `aspect_ratio` 是否合法。

**Q：视频生成失败，报错 502？**
A：Agnes API 服务暂时不可用，稍后重试。如果持续 502，检查 API Key 是否有效，或联系 Agnes 支持。