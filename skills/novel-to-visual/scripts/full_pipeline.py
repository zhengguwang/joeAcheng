#!/usr/bin/env python3
"""
小说转视频 — 一键串联脚本

用法：
  python full_pipeline.py \
    --frames-dir "帧图片所在目录" \
    --output "output.mp4" \
    --subtitle "字幕文本" \
    [--voiceover "旁白文本"] \
    [--fps 8] [--duration-per-frame 3]
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path

# ===== 自动加载压缩中间件 (COMPRESS-001) =====
sys.path.insert(0, r'C:\Users\209548\.workbuddy\skills\compression-middleware\scripts')
from middleware import compress_if_needed, get_compressor
compressor = get_compressor()
# ==============================================

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")


def run_script(script, args_list, desc):
    print(f"\n{'='*60}")
    print(f"📌 {desc}")
    print(f"{'='*60}")
    cmd = [sys.executable, script] + args_list
    result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(result.stdout)
    if result.stderr:
        print(f"[STDERR] {result.stderr[-200:]}")
    if result.returncode != 0:
        print(f"❌ {desc} 失败！")
        sys.exit(1)
    print(f"✅ {desc} 完成")
    return True


def main():
    parser = argparse.ArgumentParser(description="小说转视频一键串联脚本")
    parser.add_argument("--frames-dir", required=True, help="关键帧图片所在目录")
    parser.add_argument("--output", required=True, help="输出视频路径")
    parser.add_argument("--subtitle", help="字幕文本（烧录到视频）")
    parser.add_argument("--voiceover", help="旁白文本（生成配音并合并）")
    parser.add_argument("--fps", type=float, default=8, help="帧率 (default: 8)")
    parser.add_argument("--duration-per-frame", type=float, default=3, help="每帧停留秒数 (default: 3)")
    parser.add_argument("--voice", default="zh-CN-XiaoxiaoNeural", help="TTS 语音")
    parser.add_argument("--no-ken-burns", action="store_true", help="禁用 Ken Burns 缩放")

    args = parser.parse_args()

    SCRIPT_DIR = str(Path(__file__).resolve().parent)
    frames_dir = args.frames_dir
    output = args.output

    # 步骤 1: 帧序列 → 视频
    run_script(
        os.path.join(SCRIPT_DIR, "frame_to_video.py"),
        [
            "--dir", frames_dir,
            "--pattern", "*.png",
            "--output", output.replace(".mp4", "_step1.mp4"),
            "--fps", str(args.fps),
            "--duration", str(args.duration_per_frame),
            *(["--no-ken-burns"] if args.no_ken_burns else [])
        ],
        "步骤 1: 帧序列合成视频（Ken Burns + 过渡）"
    )

    step1_video = output.replace(".mp4", "_step1.mp4")

    # 步骤 2: 配音（可选）
    if args.voiceover:
        run_script(
            os.path.join(SCRIPT_DIR, "add_voiceover.py"),
            [
                "--video", step1_video,
                "--text", args.voiceover,
                "--voice", args.voice,
                "--output", output.replace(".mp4", "_voiceover.wav")
            ],
            "步骤 2: 生成配音 + 合并到视频"
        )
        step2_video = output.replace(".mp4", "_step1_with_audio.mp4")
    else:
        print("\n⏭️  跳过配音步骤")
        step2_video = step1_video

    # 步骤 3: 字幕（可选）
    if args.subtitle:
        run_script(
            os.path.join(SCRIPT_DIR, "add_subtitles.py"),
            [
                "--text", args.subtitle,
                "--video", step2_video,
                "--output", output
            ],
            "步骤 3: 生成字幕 + 烧录到视频"
        )
    else:
        import shutil
        shutil.copy2(step2_video, output)
        print(f"\n⏭️  跳过字幕步骤，直接复制: {output}")

    print(f"\n{'='*60}")
    print(f"🎉 最终视频: {output}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
