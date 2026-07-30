#!/usr/bin/env python3
"""
小说→动漫 一键流水线
整合 novel-to-visual 的分析输出 + agnes-image-video 的生成 + FFmpeg 视频合成

Usage:
    python build_novel_video.py --scenes analysis.json --output final.mp4
    python build_novel_video.py --sketch-only  # 只输出合成方案，不实际生成
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

# ===== 自动加载压缩中间件 (COMPRESS-001) =====
sys.path.insert(0, r'C:\Users\209548\.workbuddy\skills\compression-middleware\scripts')
from middleware import compress_if_needed, get_compressor
compressor = get_compressor()
# ==============================================

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

SKILL_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_DIR / "scripts"
AGNES_SCRIPT = Path.home() / ".workbuddy/skills/agnes-image-video/scripts/agnes-gen.py"


def check_dependencies():
    """检查依赖是否可用"""
    missing = []
    
    # FFmpeg
    try:
        import imageio_ffmpeg
        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
        subprocess.run([ffmpeg, "-version"], capture_output=True, check=True)
    except Exception:
        missing.append("FFmpeg (pip install imageio-ffmpeg)")
    
    # Edge TTS (用于配音)
    try:
        import edge_tts
    except ImportError:
        missing.append("edge-tts (pip install edge-tts)")
    
    # Agnes 生成脚本
    if not AGNES_SCRIPT.exists():
        missing.append(f"Agnes 生成脚本 (未找到: {AGNES_SCRIPT})")
    
    return missing


def estimate_cost(scenes: list) -> dict:
    """估算生成成本"""
    image_count = sum(1 for s in scenes if s.get("format", "image") == "image")
    video_count = sum(1 for s in scenes if s.get("format") == "video")
    
    return {
        "image_count": image_count,
        "video_count": video_count,
        "total_scenes": len(scenes),
        "estimate_minutes": image_count * 1 + video_count * 10,  # 粗略估算
        "api_calls": image_count + video_count
    }


def sketch_pipeline(scenes_path: str, output: str):
    """输出合成方案预览（不实际生成）"""
    with open(scenes_path, "r", encoding="utf-8") as f:
        scenes = json.load(f)
    
    cost = estimate_cost(scenes)
    
    print("=" * 60)
    print("📋 小说→动漫 合成方案")
    print("=" * 60)
    print(f"场景总数: {cost['total_scenes']}")
    print(f"  - 图片场景: {cost['image_count']}")
    print(f"  - 视频场景: {cost['video_count']}")
    print(f"预计 API 调用: {cost['api_calls']} 次")
    print(f"预计耗时: {cost['estimate_minutes']} 分钟")
    print()
    print("场景列表:")
    for i, s in enumerate(scenes, 1):
        fmt = "🎬" if s.get("format") == "video" else "🖼"
        stars = s.get("importance", "⭐⭐⭐")
        print(f"  {fmt} [{i:02d}] {s.get('title', '未命名')} ({stars})")
    print()
    print("最终输出:", output)
    
    # 输出 FFmpeg 合成命令预览
    print()
    print("合成命令预览:")
    for i, s in enumerate(scenes, 1):
        fmt = s.get("format", "image")
        title = s.get("title", f"scene_{i:02d}")
        ext = "mp4" if fmt == "video" else "png"
        print(f"  input{i}: {title}.{ext}")
    
    print()
    print(f"→ ffmpeg concat → {output}")


def main():
    parser = argparse.ArgumentParser(description="小说→动漫 一键流水线")
    parser.add_argument("--scenes", help="场景列表 JSON (novel-to-visual Phase 1 输出)")
    parser.add_argument("--output", default="novel_video.mp4", help="输出视频路径")
    parser.add_argument("--sketch-only", action="store_true", help="只输出合成方案")
    parser.add_argument("--fps", type=float, default=8, help="帧率 (default: 8)")
    parser.add_argument("--duration", type=float, default=3, help="每帧停留秒数 (default: 3)")
    parser.add_argument("--no-ken-burns", action="store_true", help="禁用 Ken Burns")
    parser.add_argument("--no-voiceover", action="store_true", help="跳过配音")
    
    args = parser.parse_args()
    
    if args.sketch_only:
        if not args.scenes:
            print("❌ --sketch-only 需要 --scenes 参数")
            sys.exit(1)
        sketch_pipeline(args.scenes, args.output)
        return
    
    # 检查依赖
    missing = check_dependencies()
    if missing:
        print("❌ 缺少依赖:")
        for m in missing:
            print(f"  - {m}")
        sys.exit(1)
    
    print("✅ 所有依赖已就绪")
    
    # 加载场景列表
    if args.scenes:
        with open(args.scenes, "r", encoding="utf-8") as f:
            scenes = json.load(f)
        print(f"📋 加载 {len(scenes)} 个场景")
        cost = estimate_cost(scenes)
        print(f"   图片: {cost['image_count']}, 视频: {cost['video_count']}")
    
    print(f"\n🎬 输出: {args.output}")


if __name__ == "__main__":
    main()
