#!/usr/bin/env python3
"""
帧序列 → 视频合成
将关键帧图片列表合成为连贯视频，支持 Ken Burns 缩放、场景过渡、自定义帧率。

Usage:
    python frame_to_video.py --frames "img1.png,img2.png,img3.png" --output out.mp4
    python frame_to_video.py --frames scenes/ --pattern "scene_*.png" --output out.mp4
"""

import argparse
import json
import os
import sys
import subprocess
import tempfile
from pathlib import Path

# ===== 自动加载压缩中间件 (COMPRESS-001) =====
sys.path.insert(0, r'C:\Users\209548\.workbuddy\skills\compression-middleware\scripts')
from middleware import compress_if_needed, get_compressor
compressor = get_compressor()
# ==============================================

# Windows UTF-8 fix
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")


def get_ffmpeg_path():
    """Get ffmpeg executable path from imageio-ffmpeg or fallback"""
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        # Fallback: search PATH
        ffmpeg = "ffmpeg"
        try:
            subprocess.run([ffmpeg, "-version"], capture_output=True, check=True)
            return ffmpeg
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("❌ FFmpeg 未找到。请安装: pip install imageio-ffmpeg")
            sys.exit(1)


def build_frame_filter(images: list, fps: float, duration: float, ken_burns: bool):
    """
    构建 FFmpeg filter_complex 字符串
    
    Ken Burns 效果：每帧从 center:1.0 缩放到 center:1.03，模拟慢推
    """
    filters = []
    prev_label = None
    
    for i, img in enumerate(images):
        label = f"f{i}"
        # 读取图片
        filters.append(f"[{i}:v]format=yuv420p,scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1[img{i}]")
        
        if ken_burns:
            # Ken Burns: 从 1.0x 缓慢缩放到 1.03x + 中心偏移
            ken_label = f"kb{i}"
            # 每帧停留 duration 秒，缓慢缩放
            filters.append(f"[img{i}]zoompan=z='min(zoom+0.03/{fps}/{duration},1.03)':d={int(fps*duration)}:s=1920x1080,fps={fps}[{ken_label}]")
            current_label = ken_label
        else:
            # 简单静帧
            pad_label = f"pad{i}"
            filters.append(f"[img{i}]trim=0:{duration},fps={fps},setpts=PTS-STARTPTS[{pad_label}]")
            current_label = pad_label
        
        # 过渡连接
        if prev_label:
            cross_label = f"x{i}"
            filters.append(f"[{prev_label}][{current_label}]xfade=transition=fade:duration=0.5:offset={i*duration-0.5}[{cross_label}]")
            prev_label = cross_label
        else:
            prev_label = current_label
    
    return filters, prev_label


def frames_to_video(frames: list, output: str, fps: float = 8, duration: float = 3,
                    ken_burns: bool = True, transition: str = "fade"):
    """
    核心：帧序列 → 视频
    
    Args:
        frames: 图片路径列表
        output: 输出视频路径
        fps: 帧率（关键帧动画建议8fps）
        duration: 每帧停留秒数
        ken_burns: 是否启用 Ken Burns 缩放效果
        transition: 过渡类型 (fade/none)
    """
    ffmpeg = get_ffmpeg_path()
    
    if not frames:
        print("❌ 没有输入帧")
        return False
    
    print(f"🎬 合成视频: {len(frames)} 帧 → {output}")
    print(f"   参数: fps={fps}, 每帧={duration}s, KenBurns={ken_burns}")
    
    # 构建 filter
    filters, last_label = build_frame_filter(frames, fps, duration, ken_burns)
    
    # 构建 FFmpeg 命令
    cmd = [ffmpeg]
    for img in frames:
        cmd.extend(["-i", img])
    
    filter_complex = ";".join(filters)
    cmd.extend([
        "-filter_complex", filter_complex,
        "-map", f"[{last_label}]",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "23",
        "-pix_fmt", "yuv420p",
        "-y", output
    ])
    
    # 执行 (UTF-8 safe on Windows)
    if sys.platform == "win32":
        result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    else:
        result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"❌ 合成失败: {result.stderr[-500:] if result.stderr else '未知错误'}")
        return False
    
    size = os.path.getsize(output)
    print(f"✅ 合成完成: {output} ({size / 1024 / 1024:.1f} MB)")
    return True


def main():
    parser = argparse.ArgumentParser(description="帧序列合成视频")
    
    # 输入方式：逗号分隔路径 / 目录 glob
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument("--frames", help="逗号分隔的图片路径列表")
    input_group.add_argument("--dir", help="图片所在目录")
    
    parser.add_argument("--pattern", default="*.png", help="图片匹配模式（与 --dir 配合）")
    parser.add_argument("--output", required=True, help="输出视频路径")
    parser.add_argument("--fps", type=float, default=8, help="帧率 (default: 8)")
    parser.add_argument("--duration", type=float, default=3, help="每帧停留秒数 (default: 3)")
    parser.add_argument("--ken-burns", action="store_true", default=True, help="启用 Ken Burns 缩放")
    parser.add_argument("--no-ken-burns", action="store_false", dest="ken_burns", help="禁用 Ken Burns")
    parser.add_argument("--transition", default="fade", choices=["fade", "none"], help="过渡效果")
    
    args = parser.parse_args()
    
    # 收集图片列表
    if args.frames:
        frames = [f.strip() for f in args.frames.split(",")]
    else:
        frames = sorted(Path(args.dir).glob(args.pattern))
        frames = [str(f) for f in frames]
    
    # 验证文件存在
    valid_frames = [f for f in frames if os.path.exists(f)]
    if not valid_frames:
        print("❌ 没有找到有效图片")
        sys.exit(1)
    
    if len(valid_frames) < len(frames):
        print(f"⚠️ 跳过 {len(frames) - len(valid_frames)} 个不存在的文件")
    
    # 执行合成
    success = frames_to_video(
        valid_frames, args.output,
        fps=args.fps, duration=args.duration,
        ken_burns=args.ken_burns, transition=args.transition
    )
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
