#!/usr/bin/env python3
"""
配音合成 — 使用 Edge TTS 免费生成旁白音频

Usage:
    python add_voiceover.py --text "旁白文字内容" --output voiceover.wav
    python add_voiceover.py --text-file script.txt --output voiceover.wav
    python add_voiceover.py --text "中文" --voice zh-CN-XiaoxiaoNeural --output cn.wav
"""

import argparse
import json
import os
import subprocess
import sys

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


def generate_speech(text: str, output: str, voice: str = "zh-CN-XiaoxiaoNeural",
                   rate: str = "+0%", pitch: str = "+0Hz"):
    """
    使用 Edge TTS 生成语音
    
    可用中文语音：
    - zh-CN-XiaoxiaoNeural (女声，默认)
    - zh-CN-YunxiNeural (男声)
    - zh-CN-YunjianNeural (男声，年轻)
    - zh-CN-XiaoyiNeural (女声，活泼)
    """
    try:
        import edge_tts
    except ImportError:
        print("安装依赖: pip install edge-tts")
        subprocess.run([sys.executable, "-m", "pip", "install", "edge-tts"], check=True)
        import edge_tts
    
    import asyncio
    
    async def _generate():
        tts = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
        await tts.save(output)
    
    asyncio.run(_generate())
    
    size = os.path.getsize(output)
    duration_estimate = len(text) / 4
    print(f"✅ 配音生成: {output} ({size / 1024:.1f} KB, 约 {duration_estimate:.1f}秒)")
    
    # Now merge with existing video if --video is provided
    return True


def merge_audio_to_video(video_path: str, audio_path: str, output_path: str):
    """使用 FFmpeg 合并视频和配音"""
    ffmpeg = get_ffmpeg_path()
    
    cmd = [
        ffmpeg,
        "-i", video_path,
        "-i", audio_path,
        "-c:v", "copy",
        "-c:a", "aac",
        "-shortest",
        "-y", output_path
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    
    if result.returncode != 0:
        print(f"❌ 音频合并失败: {result.stderr[-300:]}")
        return False
    
    size = os.path.getsize(output_path)
    print(f"✅ 音频合并完成: {output_path} ({size / 1024 / 1024:.1f} MB)")
    return True


def main():
    parser = argparse.ArgumentParser(description="配音合成 (Edge TTS)")
    
    text_group = parser.add_mutually_exclusive_group(required=True)
    text_group.add_argument("--text", help="旁白文字")
    text_group.add_argument("--text-file", help="文本文件路径")
    
    parser.add_argument("--output", required=True, help="输出音频路径 (.wav 或 .mp3)")
    parser.add_argument("--video", help="输入视频路径（合并配音到视频）")
    parser.add_argument("--voice", default="zh-CN-XiaoxiaoNeural",
                        help="语音 (default: zh-CN-XiaoxiaoNeural)")
    parser.add_argument("--rate", default="+0%", help="语速调整 (如 +20% 更快)")
    parser.add_argument("--pitch", default="+0Hz", help="音高调整 (如 +20Hz)")
    
    args = parser.parse_args()
    
    if args.text_file:
        with open(args.text_file, "r", encoding="utf-8") as f:
            text = f.read().strip()
    else:
        text = args.text
    
    if not text:
        print("❌ 文本为空")
        sys.exit(1)
    
    success = generate_speech(text, args.output, args.voice, args.rate, args.pitch)
    
    # If --video provided, merge audio into video
    if args.video:
        audio_output = args.output
        video_output = args.video.replace(".mp4", "_with_audio.mp4")
        merge_audio_to_video(args.video, audio_output, video_output)


if __name__ == "__main__":
    main()
