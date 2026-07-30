---
name: bili-note
description: Extract Bilibili videos and opus/article posts into readable Markdown
  knowledge notes. Use when the user asks to 提取/提炼/总结/整理 B站 or bilibili video/图文/动态/opus
  content, save a B站 note to a local knowledge base, include useful comments, handle
  multi-part videos, fetch B站 AI subtitles, download opus images, or fall back to
  audio transcription.
version: 1.0.0
trigger_words:
- bili
- note
- API接口
- API
agent_created: false
update_date: '2026-06-30'
data_source: bili-note | 2026-06-30
---

# Bili Note

把 B站视频和图文动态变成可检索、可复用的 Markdown 知识笔记。视频优先拿字幕；字幕拿不到时再转写音频；图文优先抓正文、图片和代码块；用户要评论区时抓取评论并过滤无关讨论。

联网或登录态操作必须先使用 `web-access`。

网页 AI 字幕当前只支持 Chrome + `web-access` 路线：让已登录的 B站页面自己请求字幕接口。不要把 Edge、Playwright 临时浏览器或原生 CDP 端口当成等价替代，除非脚本已经明确支持。

### 替代路线：Playwright + 原生 Chrome CDP（端口 9222）
当 `web-access` 不可用但用户本地 Chrome 已开启远程调试时（`chrome://inspect/#remote-debugging` 勾选后，或已启动 `--remote-debugging-port=9222`），可用 Node.js + Playwright 直接连接现有 Chrome，在已登录的 B站页面上执行 JavaScript 抓取 AI 字幕：

```powershell
# 1. 确保 Chrome 远程调试已启用（端口 9222 可访问）
curl -s http://localhost:9222/json/version

# 2. 用 Playwright 连接 Chrome，打开视频页，抓取 AI 字幕
$NODE_PATH = "C:\Users\209548\.workbuddy\binaries\node\versions\22.22.2\node_modules"
$playwright = "$NODE_PATH\@playwright\cli\node_modules"
node -e "..."
```

详细参考本项目 `scripts/fetch_ai_subtitles_cdp.py`（备用脚本，需安装 `websocket-client`）。

## 依赖与环境检查

默认路线尽量零第三方 Python 依赖：视频元数据、公开字幕、图文正文、图片清单、评论、归档、证据索引和笔记预算都用标准库完成。网页 AI 字幕和音频 ASR 是增强路线，不是启动门槛。

第一次使用、换机器、用户怀疑依赖不全，或准备使用网页 AI 字幕 / ASR 兜底时，先运行：

```powershell
$skill = "$env:USERPROFILE\.workbuddy\skills\bili-note"
$py = "C:\Users\209548\.workbuddy\binaries\python\versions\3.13.12\python.exe"
& $py "$skill\scripts\check_environment.py"
```

根据检查结果选择路线：

- `public_subtitles_comments_archive=OK`：优先走默认字幕/图文、评论和归档流程。
- `browser_ai_subtitles=OK`：当公开接口只有 `ai-zh` 且 `subtitle_url` 为空时，走 Chrome + `web-access` 网页 AI 字幕。
- `audio_asr_fallback=OK`：只有字幕和网页 AI 字幕都不可得、且用户确实需要完整转写时，才走音频 ASR。
- 某个增强能力缺失时，只说明该路线暂不可用；不要把它说成整个 skill 不可用。
- 网页登录态只通过 `web-access` 已授权的 Chrome 页面使用；不要读取或复制 Cookie/profile，不要强制结束用户浏览器进程。没有 Chrome + `web-access` 时就跳过网页 AI 字幕并说明覆盖范围。

## 默认流程

1. 读清用户要什么：视频或图文链接、是否要评论区、保存路径、是否需要全文材料或只要提炼。
2. 如果是首次使用、依赖状态不明、字幕抓取失败或用户要求 ASR，先用 `check_environment.py` 判断当前可走路线。
3. 优先用 `run_bili_note.py` 一键完成可自动化部分。它会自动识别 `/video/BV...`、`/opus/...`、`/dynamic/...` 或纯 opus id。
4. 如果是图文/动态，走 `extract_bilibili_opus.py` 路线：抓正文、标题、作者、发布时间、图片、代码块、图文证据索引；用户加 `--comments` 时抓图文评论。
5. 如果是视频，优先下载字幕：
   - 普通字幕 URL 可用时，直接用 `--download-subtitles`。
   - 如果普通接口显示 `ai-zh` 但 `subtitle_url` 为空，不要说"没有字幕"；改走"网页 AI 字幕"流程。
   - 如果字幕仍不可得，再按需要下载音频并用 ASR 转写。
6. 用户要求评论区时，用 `--comments` 抓取主评论和子评论；写入笔记时过滤打卡、求资料、广告、闲聊等技术无关内容。
7. 归档原始材料：把完整字幕或图文正文、图片、完整评论、元数据和 JSONL 索引存到知识库旁边的长期目录。
8. 写前定标：必须先读取 `metadata/note_budget.json`，把推荐字数区间、压缩比目标、写作粒度、互动质量倍率和证据块数量作为本次笔记的写作目标。视频按时长、字幕字数、证据块、评论量和互动质量定标；图文按正文长度、图片/代码/证据块、评论量和互动质量定标。
9. 按预算写 Markdown：默认写成"学习型笔记"，目标是让人或 Agent 像学完一节课或读完一篇教程一样获得概念、方法、判断标准、实践步骤和自测题；根据预算决定详略，不要把长课和短视频写成差不多字数。来源、覆盖范围和归档路径放到后半部分。正文证据默认用论文式编号 `[1][2]`，不直接堆长证据 ID。
10. 写后验收：用 `score_bili_note.py` 校验笔记字数、压缩比、每分钟/每篇笔记密度和证据引用比例。评分只做 QA 和微调，不代替写前定标；太短时优先补"学习收获、知识地图、概念卡、实战流程、坑点、自测题"，不要只堆分P摘要或段落摘要。

## 常用命令

在 PowerShell 中先设定 skill 路径：

```powershell
$skill = "$env:USERPROFILE\.workbuddy\skills\bili-note"
$py = "C:\Users\209548\.workbuddy\binaries\python\versions\3.13.12\python.exe"
```

### 0. 检查依赖和可用路线

```powershell
& $py "$skill\scripts\check_environment.py"
```

需要给其他脚本读取时输出 JSON：

```powershell
& $py "$skill\scripts\check_environment.py" --json
```

### 1. 一键提取和归档

默认先用总入口。它会自动跳过已有输出，适合断点续跑。

```powershell
& $py "$skill\scripts\run_bili_note.py" "https://www.bilibili.com/video/BVxxxx/" `
  --work-dir ".\tmp_bili_extract" `
  --archive-dir "D:\knowledge\知识库\Rag技术\原始材料\BVxxxx_视频短标题" `
  --comments
```

图文/动态也用同一个入口：

```powershell
& $py "$skill\scripts\run_bili_note.py" "https://www.bilibili.com/opus/1194341967364882439" `
  --work-dir ".\tmp_bili_opus" `
  --archive-dir "D:\knowledge\知识库\Rag技术\原始材料\O1194341967364882439_图文短标题" `
  --comments
```

如果只想保存图文正文和图片 URL，不下载图片文件，加：

```powershell
--no-download-images
```

如果普通接口没有字幕，但网页播放器能拿到 AI 字幕，先用 `web-access` 打开已登录 Chrome 里的视频页并取得 target id，然后加：

```powershell
--browser-target "CDP_TARGET_ID"
```

运行后先看：

- `bili_note_run_report.md`：本次跑了什么、跳过了什么、下一步读哪里。
- `archive_dir/indexes/证据索引.jsonl`：写总结时可引用的图文/字幕/评论证据块。
- `archive_dir/indexes/图文全集.md`：完整图文正文合集。
- `archive_dir/indexes/字幕全集.md`：完整字幕合集。
- `archive_dir/metadata/note_budget.json`：推荐笔记字数、压缩比和写作粒度。

### 2. 抓元数据和分P目录

```powershell
& $py "$skill\scripts\extract_bilibili.py" "BVxxxx" --out ".\tmp_bili_extract"
```

### 3. 下载普通公开字幕

```powershell
& $py "$skill\scripts\extract_bilibili.py" "BVxxxx" --out ".\tmp_bili_extract" --parts all --download-subtitles
```

### 4. 下载网页 AI 字幕

当 `subtitle_probe.json` 里有 `ai-zh`，但 `subtitle_url` 为空时，使用这条路线。当前脚本需要 Chrome + `web-access` 的 `/targets` 和 `/eval` 代理接口；原生 Edge/Chrome DevTools 端口不能直接传给这个脚本。

1. 用 `web-access` 打开已登录 Chrome 中的 B站视频页，确认页面已加载。
2. 查看浏览器 target id：

```powershell
curl.exe -s http://localhost:3456/targets
```

3. 下载 AI 字幕：

```powershell
& $py "$skill\scripts\fetch_browser_ai_subtitles.py" --target "CDP_TARGET_ID" --out ".\tmp_bili_extract"
```

输出包括：

- `browser_ai_subtitle_urls.json`：每个分P的 AI 字幕 URL。
- `browser_ai_subtitle_manifest.json`：下载清单。
- `browser_ai_subtitles\*.txt`：纯文本字幕。
- `browser_ai_subtitles\*.srt`：SRT 字幕。
- `browser_ai_subtitles\*.subtitle.json`：B站原始字幕 JSON。

### 5. 抓评论区

```powershell
& $py "$skill\scripts\extract_bilibili.py" "BVxxxx" --out ".\tmp_bili_extract" --comments
```

图文评论用总入口或图文脚本：

```powershell
& $py "$skill\scripts\extract_bilibili_opus.py" "https://www.bilibili.com/opus/1194341967364882439" --out ".\tmp_bili_opus" --comments
```

### 6. 音频 ASR 兜底

### 7. 归档完整材料

### 8. 写前读取预算，写后验收信噪比

## 笔记写法

## 相关文件