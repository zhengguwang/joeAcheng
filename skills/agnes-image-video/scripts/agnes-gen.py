#!/usr/bin/env python3
"""
agnes-gen.py — 调用 Agnes Image 2.1 Flash 和 Agnes Video V2.0 API
支持：文生图、图生图、文生视频、图生视频
内置异步轮询 + 超时处理，避免 WorkBuddy 工具超时问题

配置：将 API Key 填入下方 AGNES_API_KEY 变量，或通过环境变量 AGNES_API_KEY 注入
"""

import sys
import json
import time
import os
import argparse
import urllib.request
import urllib.error
import base64
import mimetypes

# ===== 自动加载压缩中间件 (COMPRESS-001) =====
sys.path.insert(0, r'C:\Users\209548\.workbuddy\skills\compression-middleware\scripts')
from middleware import compress_if_needed, get_compressor
compressor = get_compressor()
# ==============================================

# ========== 配置 ==========
AGNES_API_KEY = os.environ.get("AGNES_API_KEY", "sk-7yZGl7FGKB0RM9pxoYv9YjFcjIFz6rAt3enYE9PhzFKd2xC8")
AGNES_BASE_URL = "https://apihub.agnes-ai.com/v1"

# 超时配置
IMAGE_MAX_WAIT = 120        # 文生图最大等待（秒），同步 API 一般 < 30s
VIDEO_POLL_INTERVAL = 10  # 文生视频轮询间隔（秒）
VIDEO_MAX_WAIT = 600       # 文生视频最大等待（秒）= 10 分钟
REQUEST_TIMEOUT = 600        # 单次 HTTP 请求超时（秒），视频提交可能很慢
# ==========================


def log(msg):
    """输出到 stderr，避免和 stdout 的 JSON 结果混淆"""
    print(msg, file=sys.stderr, flush=True)


def api_request(method, path, body=None):
    """通用 API 请求封装，带超时和错误处理"""
    url = AGNES_BASE_URL + path
    headers = {
        "Authorization": f"Bearer {AGNES_API_KEY}",
        "Content-Type": "application/json",
    }
    data = json.dumps(body).encode("utf-8") if body else None

    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body_text = e.read().decode("utf-8")[:500]
        raise RuntimeError(f"HTTP {e.code}: {body_text}")
    except Exception as e:
        raise RuntimeError(f"请求失败: {e}")


def download_file(url, output_path):
    """下载文件到本地"""
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT * 2) as resp:
        data = resp.read()
    with open(output_path, "wb") as f:
        f.write(data)
    return output_path


def validate_num_frames(n):
    """num_frames 必须满足 8 * k + 1，如 1, 9, 17, 25, 33, ..."""
    if n < 1:
        return 1
    k = (n - 1) // 8
    return 8 * k + 1


# ==================== 图像生成 ====================

def image_generate(prompt, image_path=None, output_path=None,
                   aspect_ratio="16:9", max_wait=IMAGE_MAX_WAIT):
    """
    调用 Agnes Image 2.1 Flash 生成图片
    - prompt: 文本提示词
    - image_path: 可选，输入图片路径（图生图）
    - output_path: 可选，保存路径；不指定则自动生成
    - aspect_ratio: 宽高比，如 "16:9"、"1:1"、"9:16"
    - max_wait: 最大等待时间（秒）
    """
    log(f"[Image] 提交生图任务...")
    log(f"  prompt: {prompt[:80]}{'...' if len(prompt) > 80 else ''}")

    # 构造请求体（Agnes Image 兼容 OpenAI images.generations 格式）
    # 注意：不支持 response_format 和 n 参数
    body = {
        "model": "agnes-image-2.1-flash",
        "prompt": prompt,
    }

    if aspect_ratio:
        body["size"] = aspect_ratio

    if image_path:
        # Agnes Image 需要公网 URL
        if image_path.startswith("http"):
            body["image"] = image_path
            log(f"  image: {image_path[:80]}... (图生图)")
        else:
            log(f"  image: {image_path}")
            log(f"  [图生图] 请使用图片的公网 URL")
            raise RuntimeError("图生图功能需要图片的公网 URL，Agnes API 暂不支持 base64 输入。")

    result = api_request("POST", "/images/generations", body)
    log(f"[Image] 生成成功，开始下载...")

    # API 返回格式：{"data": [{"url": "..."}]}
    data_list = result.get("data", [])
    if not data_list:
        raise RuntimeError(f"API 返回为空: {result}")

    item = data_list[0]
    image_url = item.get("url")
    if not image_url:
        raise RuntimeError(f"未获取到图片 URL: {result}")

    if output_path is None:
        ts = time.strftime("%Y%m%d_%H%M%S")
        output_path = f"generated_image_{ts}.png"

    log(f"[Image] 下载图片: {image_url[:80]}...")
    download_file(image_url, output_path)
    log(f"[Image] 已保存 → {output_path}")

    result_json = {
        "status": "success",
        "local_path": os.path.abspath(output_path),
        "remote_url": image_url,
        "revised_prompt": item.get("revised_prompt", ""),
    }
    print(json.dumps(result_json, ensure_ascii=False))
    return result_json


# ==================== 视频生成 ====================

def video_create(prompt, image_path=None, output_path=None,
                 height=768, width=1152, num_frames=121, frame_rate=24,
                 max_wait=VIDEO_MAX_WAIT, poll_interval=VIDEO_POLL_INTERVAL):
    """
    调用 Agnes Video V2.0 生成视频（异步）
    - prompt: 文本提示词
    - image_path: 可选，输入图片路径（图生视频）
    - output_path: 可选，保存路径
    - height/width: 视频分辨率
    - num_frames: 帧数，必须满足 8k+1（如 9/17/25/33/.../121）
    - frame_rate: 帧率
    - max_wait / poll_interval: 异步轮询超时控制
    """
    log(f"[Video] 提交生视频任务...")
    log(f"  prompt: {prompt[:80]}{'...' if len(prompt) > 80 else ''}")
    log(f"  resolution: {width}x{height}, frames={num_frames}, fps={frame_rate}")

    # num_frames 校验：必须是 8k+1
    valid_nf = validate_num_frames(num_frames)
    if valid_nf != num_frames:
        log(f"[Video] ⚠️ num_frames={num_frames} 无效，自动调整为 {valid_nf}（必须是 8k+1）")
        num_frames = valid_nf

    body = {
        "model": "agnes-video-v2.0",
        "prompt": prompt,
        "height": height,
        "width": width,
        "num_frames": num_frames,
        "frame_rate": frame_rate,
    }

    if image_path:
        # Agnes Video V2.0 需要公网 URL
        if image_path.startswith("http"):
            log(f"  image: {image_path[:80]}... (图生视频)")
        else:
            log(f"  image: {image_path} (图生视频)")
            log(f"  [图生视频] 请使用图片的公网 URL")
            raise RuntimeError("图生视频功能需要图片的公网 URL，Agnes API 暂不支持 base64 输入。请先上传到图床获取 URL，或传入 URL 作为参数。")

    # 提交任务
    result = api_request("POST", "/videos", body)
    task_id = result.get("id")
    if not task_id:
        raise RuntimeError(f"提交失败，未返回 task_id: {result}")

    log(f"[Video] 任务已提交，task_id={task_id}，开始轮询...")
    log(f"[Video] 最大等待时间: {max_wait}秒，轮询间隔: {poll_interval}秒")

    # 异步轮询：GET /v1/videos/{task_id}
    start = time.time()
    while time.time() - start < max_wait:
        elapsed = int(time.time() - start)
        log(f"[Video] 轮询（已等待 {elapsed}s）...")

        try:
            status_result = api_request("GET", f"/videos/{task_id}")
        except RuntimeError as e:
            log(f"[Video] 查询失败（重试）: {e}")
            time.sleep(poll_interval)
            continue

        status = (status_result.get("status") or "").lower()
        progress = status_result.get("progress", 0)
        log(f"[Video] 状态: {status}, 进度: {progress}%")

        if status == "completed":
            log("[Video] 生成成功！开始下载...")
            return _video_download(status_result, output_path, task_id)

        if status in ("failed", "error", "cancelled"):
            raise RuntimeError(f"视频生成失败，状态: {status}，详情: {status_result}")

        # 还在处理中，继续等待
        time.sleep(poll_interval)

    # 超时：返回 task_id 供用户稍后查询
    log(f"[Video] ⚠️ 轮询超时（{max_wait}s），任务仍在后台处理")
    log(f"[Video] 可用以下命令稍后查询结果:")
    log(f"  python3 {sys.argv[0]} video-status --task-id {task_id}")
    result_json = {
        "status": "timeout",
        "task_id": task_id,
        "message": f"任务仍在后台处理，请稍后使用 video-status 命令查询",
    }
    print(json.dumps(result_json, ensure_ascii=False))
    return result_json


def _video_download(api_result, output_path, task_id=""):
    """从 API 结果中下载视频到本地"""
    # 成功响应中，视频 URL 的可能位置（按优先级）
    video_url = None

    # Agnes Video V2.0 完成时，URL 在 remixed_from_video_id 字段
    if api_result.get("remixed_from_video_id"):
        video_url = api_result["remixed_from_video_id"]
    # 通用字段
    elif api_result.get("result_url"):
        video_url = api_result["result_url"]
    elif api_result.get("url"):
        video_url = api_result["url"]
    # 嵌套 videos 数组
    elif api_result.get("videos"):
        v = api_result["videos"]
        if isinstance(v, list) and len(v) > 0:
            video_url = v[0].get("url")
        elif isinstance(v, dict):
            video_url = v.get("url")

    if not video_url:
        log(f"[Video] 警告：未找到视频 URL，完整响应: {json.dumps(api_result, ensure_ascii=False)[:500]}")
        raise RuntimeError(f"未获取到视频 URL，完整响应: {json.dumps(api_result, ensure_ascii=False)[:200]}")

    if output_path is None:
        ts = time.strftime("%Y%m%d_%H%M%S")
        output_path = f"generated_video_{ts}.mp4"

    log(f"[Video] 下载视频: {video_url[:80]}...")
    download_file(video_url, output_path)
    log(f"[Video] 已保存 → {output_path}")

    result_json = {
        "status": "success",
        "local_path": os.path.abspath(output_path),
        "remote_url": video_url,
        "task_id": task_id,
    }
    print(json.dumps(result_json, ensure_ascii=False))
    return result_json


def video_status(task_id, output_path=None):
    """查询视频生成任务状态（用于超时后手动查询）"""
    log(f"[Video] 查询任务状态，task_id={task_id}...")
    result = api_request("GET", f"/videos/{task_id}")

    status = (result.get("status") or "").lower()
    if status == "completed":
        log("[Video] 任务已完成，下载视频...")
        return _video_download(result, output_path, task_id)
    elif status in ("failed", "error", "cancelled"):
        raise RuntimeError(f"视频生成失败: {result}")
    else:
        progress = result.get("progress", 0)
        log(f"[Video] 任务仍在处理中，状态: {status}，进度: {progress}%")
        result_json = {"status": "processing", "task_id": task_id, "progress": progress}
        print(json.dumps(result_json, ensure_ascii=False))
        return result_json


# ==================== CLI 入口 ====================

def main():
    parser = argparse.ArgumentParser(description="Agnes Image/Video 生成工具")
    subparsers = parser.add_subparsers(dest="command", help="子命令")

    # 文生图 / 图生图
    img_parser = subparsers.add_parser("image", help="生成图片")
    img_parser.add_argument("prompt", help="文本提示词")
    img_parser.add_argument("--image", help="输入图片路径（图生图，需要公网 URL）")
    img_parser.add_argument("--image-url", help="输入图片 URL（图生图，推荐方式）")
    img_parser.add_argument("--output", help="输出图片路径")
    img_parser.add_argument("--aspect-ratio", default="16:9", help="宽高比（默认 16:9）")
    img_parser.add_argument("--max-wait", type=int, default=IMAGE_MAX_WAIT)

    # 文生视频 / 图生视频
    vid_parser = subparsers.add_parser("video", help="生成视频")
    vid_parser.add_argument("prompt", help="文本提示词")
    vid_parser.add_argument("--image", help="输入图片路径（图生视频，需要公网 URL）")
    vid_parser.add_argument("--image-url", help="输入图片 URL（图生视频，推荐方式）")
    vid_parser.add_argument("--output", help="输出视频路径")
    vid_parser.add_argument("--height", type=int, default=768)
    vid_parser.add_argument("--width", type=int, default=1152)
    vid_parser.add_argument("--num-frames", type=int, default=121,
                           help="帧数，必须是 8k+1（如 9/17/25/33/.../121）")
    vid_parser.add_argument("--frame-rate", type=int, default=24)
    vid_parser.add_argument("--max-wait", type=int, default=VIDEO_MAX_WAIT)
    vid_parser.add_argument("--poll-interval", type=int, default=VIDEO_POLL_INTERVAL)

    # 查询视频状态
    status_parser = subparsers.add_parser("video-status", help="查询视频任务状态")
    status_parser.add_argument("--task-id", required=True, help="视频任务 ID（task_id）")
    status_parser.add_argument("--output", help="输出视频路径")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    try:
        if args.command == "image":
            # 支持 --image（本地路径）或 --image-url（公网 URL）
            if args.image_url:
                body_image = args.image_url
            elif args.image:
                body_image = args.image
            else:
                body_image = None
            
            image_generate(
                prompt=args.prompt,
                image_path=body_image,
                output_path=args.output,
                aspect_ratio=args.aspect_ratio,
                max_wait=args.max_wait,
            )
        elif args.command == "video":
            # 支持 --image（本地路径）或 --image-url（公网 URL）
            if args.image_url:
                body_image = args.image_url
            elif args.image:
                body_image = args.image
            else:
                body_image = None
            
            video_create(
                prompt=args.prompt,
                image_path=body_image,
                output_path=args.output,
                height=args.height,
                width=args.width,
                num_frames=args.num_frames,
                frame_rate=args.frame_rate,
                max_wait=args.max_wait,
                poll_interval=args.poll_interval,
            )
        elif args.command == "video-status":
            video_status(task_id=args.task_id, output_path=args.output)
    except RuntimeError as e:
        err_json = {"status": "error", "message": str(e)}
        print(json.dumps(err_json, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
