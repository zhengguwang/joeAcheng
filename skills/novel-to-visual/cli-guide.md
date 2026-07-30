---
name: novel-to-visual-cli
description: 小说文字 → 动漫视频的完整命令行流水线。触发词：小说转视频、小说转动漫、文字生成视频、novel-to-visual。当用户提供小说文本并要求生成动漫/视频时使用。将小说解析为关键帧 → 用 Agnes API 生成图片 → FFmpeg 合成视频 → 加配音 + 字幕。
agent_created: true
---

# 小说转视频 一键 CLI 流水线

> 一行命令完成：小说文字 → 关键帧 → 动漫视频（带配音 + 字幕）

---

## 使用说明

### 方式一：手动分步执行（可控性强，推荐调试时用）

```bash
# 前提：已有 agnes 生成的关键帧图片（如 scene_01.png, scene_02.png ...）
FRAMES_DIR="your_frames_folder"

# 步骤 1：帧序列合成视频
python ~/.workbuddy/skills/novel-to-visual/scripts/frame_to_video.py \
  --dir "$FRAMES_DIR" --pattern "*.png" \
  --output temp_video.mp4 \
  --fps 8 --duration 3

# 步骤 2：配音
python ~/.workbuddy/skills/novel-to-visual/scripts/add_voiceover.py \
  --text "旁白文字" \
  --output voiceover.wav

# 步骤 3：配音合并到视频
python ~/.workbuddy/skills/novel-to-visual/scripts/add_voiceover.py \
  --video temp_video.mp4 \
  --text "旁白文字" \
  --output voiceover.wav

# 步骤 4：加字幕
python ~/.workbuddy/skills/novel-to-visual/scripts/add_subtitles.py \
  --text "字幕文本" \
  --video temp_video.mp4 \
  --output final_video.mp4
```

### 方式二：自动串联脚本

```bash
# 创建一个一键脚本 run_novel_pipeline.sh/bat
# 输入：小说文本文件路径 + 输出目录
# 自动执行：解析 → 生成分镜 → 调用 agnes → 合成视频
```

---

## 依赖要求

| 依赖 | 安装命令 | 说明 |
|------|---------|------|
| FFmpeg | 已内置（通过 imageio-ffmpeg） | 视频合成核心 |
| Edge TTS | `pip install edge-tts` | 免费配音 |
| Agnes API Key | 已配置在 skill 中 | 图片生成 |
