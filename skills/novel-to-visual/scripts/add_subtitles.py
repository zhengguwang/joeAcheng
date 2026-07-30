#!/usr/bin/env python3
"""
字幕生成 & 注入 — 从剧情文本生成 SRT 字幕，并烧录到视频

Usage:
    python add_subtitles.py --text "字幕文本" --video input.mp4 --output out.mp4
    python add_subtitles.py --srt subtitles.srt --video input.mp4 --output out.mp4
    python add_subtitles.py --text "字幕" --output-only subtitles.srt
"""

import argparse
import json
import os
import subprocess
import sys
import textwrap
from pathlib import Path

# ===== 自动加载压缩中间件 (COMPRESS-001) =====
sys.path.insert(0, r'C:\Users\209548\.workbuddy\skills\compression-middleware\scripts')
from middleware import compress_if_needed, get_compressor
compressor = get_compressor()
# ==============================================

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")


def get_ffmpeg_path():
    """Get ffmpeg from imageio-ffmpeg"""
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        return "ffmpeg"


def text_to_srt(text: str, chunk_duration: float = 3.0) -> str:
    """
    将文本分段为 SRT 字幕格式
    
    按句号分段，每段对应一个字幕块，持续时间固定
    """
    # 按标点符号分段
    import re
    sentences = re.split(r'[。！？\n]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    
    srt_lines = []
    current_time = 0.0
    
    for i, sentence in enumerate(sentences, 1):
        # 估算朗读时长：中文约 4字/秒
        est_duration = max(chunk_duration, len(sentence) / 4)
        
        # 时间戳
        start_h = int(current_time // 3600)
        start_m = int((current_time % 3600) // 60)
        start_s = current_time % 60
        end_time = current_time + est_duration
        end_h = int(end_time // 3600)
        end_m = int((end_time % 3600) // 60)
        end_s = end_time % 60
        
        srt_lines.append(f"{i}")
        srt_lines.append(f"{start_h:02d}:{start_m:02d}:{start_s:06.3f} --> {end_h:02d}:{end_m:02d}:{end_s:06.3f}")
        srt_lines.append(sentence)
        srt_lines.append("")
        
        current_time = end_time
    
    return "\n".join(srt_lines)


def burn_subtitles(video_path: str, srt_path: str, output_path: str):
    """
    将 SRT 字幕烧录到视频（硬字幕，永久显示）
    """
    ffmpeg = get_ffmpeg_path()
    
    # Use SRT as subtitle input stream (cross-platform compatible)
    cmd = [
        ffmpeg,
        "-i", video_path,
        "-i", srt_path,
        "-c:v", "libx264",
        "-c:a", "copy",
        "-c:s", "mov_text",
        "-metadata:s:s:0", "language=chi",
        "-y", output_path
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"❌ 字幕烧录失败: {result.stderr[-300:]}")
        return False
    
    size = os.path.getsize(output_path)
    print(f"✅ 字幕烧录完成: {output_path} ({size / 1024 / 1024:.1f} MB)")
    return True


def main():
    parser = argparse.ArgumentParser(description="字幕生成与烧录")
    
    parser.add_argument("--text", help="字幕文本内容")
    parser.add_argument("--text-file", help="字幕文本文件")
    parser.add_argument("--srt", help="已有的 SRT 文件（跳过生成）")
    parser.add_argument("--video", help="输入视频路径（不提供则只生成 SRT）")
    parser.add_argument("--output", help="输出视频/字幕路径")
    parser.add_argument("--output-only", action="store_true", help="只输出 SRT 文件，不烧录")
    parser.add_argument("--chunk-duration", type=float, default=3.0, help="每段字幕默认时长 (秒)")
    
    args = parser.parse_args()
    
    # 1. 获取 SRT 内容
    if args.srt:
        srt_content = Path(args.srt).read_text(encoding="utf-8")
        srt_path = args.srt
    elif args.text or args.text_file:
        if args.text_file:
            text = Path(args.text_file).read_text(encoding="utf-8")
        else:
            text = args.text
        
        srt_content = text_to_srt(text, args.chunk_duration)
        srt_path = args.output if args.output_only else os.path.splitext(args.output or "output.mp4")[0] + ".srt"
        Path(srt_path).write_text(srt_content, encoding="utf-8")
        print(f"✅ 字幕生成: {srt_path} ({len(srt_content.splitlines())} 行)")
    else:
        print("❌ 请提供 --text、--text-file 或 --srt")
        sys.exit(1)
    
    # 2. 烧录到视频
    if args.video and args.output and not args.output_only:
        burn_subtitles(args.video, srt_path, args.output)
    elif args.output_only:
        print(f"✅ 字幕文件: {args.output}")
    elif not args.video:
        print(f"✅ 字幕文件: {srt_path}")
        print("   (未提供 --video，跳过烧录)")


if __name__ == "__main__":
    main()
