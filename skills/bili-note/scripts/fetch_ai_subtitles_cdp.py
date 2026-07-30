#!/usr/bin/env python3
"""Fetch AI subtitles from Bilibili via CDP (Chrome DevTools Protocol)."""

import json
import urllib.request
import time
from pathlib import Path

CDP_WS = "ws://localhost:9222/devtools/page/13A0DDF3028C8E89C98B3C7A79131933"
BVID = "BV184jy6nEyo"
VIDEO_URL = f"https://www.bilibili.com/video/{BVID}/"
OUT_DIR = Path(__file__).resolve().parent.parent / "tmp_bili_extract"
OUT_DIR.mkdir(parents=True, exist_ok=True)

code = """
(async () => {
  const aid = window.__INITIAL_STATE__.aid || window.__INITIAL_STATE__.videoData?.aid;
  const bvid = window.__INITIAL_STATE__.bvid || window.__INITIAL_STATE__.videoData?.bvid;
  const cid = (window.__INITIAL_STATE__.videoData?.pages || [])[0]?.cid ||
              (window.__INITIAL_STATE__.pages || [])[0]?.cid;
  if (!bvid || !cid) return { error: 'no bvid/cid', state: Object.keys(window.__INITIAL_STATE__ || {}) };
  
  const url = `https://api.bilibili.com/x/player/wbi/v2?bvid=${encodeURIComponent(bvid)}&cid=${encodeURIComponent(cid)}&aid=${encodeURIComponent(aid || '')}`;
  try {
    const resp = await fetch(url, { credentials: 'include' });
    const data = await resp.json();
    const subtitles = data?.data?.subtitle?.subtitles || [];
    return {
      bvid,
      cid,
      aid: aid || '',
      code: data.code,
      subtitle_count: subtitles.length,
      subtitles: subtitles.map(s => ({
        lan: s.lan,
        lan_doc: s.lan_doc,
        ai_status: s.ai_status,
        subtitle_url: s.subtitle_url || '',
        type: s.type
      }))
    };
  } catch (e) {
    return { error: String(e), bvid, cid };
  }
})()
"""

def navigate_and_fetch():
    import websocket
    import ssl
    
    ws = websocket.create_connection(CDP_WS, timeout=30, sslopt={"cert_reqs": ssl.CERT_NONE})
    
    def send(method, params=None):
        msg = json.dumps({"id": int(time.time() * 1000), "method": method, "params": params or {}})
        ws.send(msg)
        while True:
            resp = json.loads(ws.recv())
            if resp.get("id") == int(time.time() * 1000):
                return resp.get("result")
    
    # Navigate to video page
    print("Navigating to video page...")
    send("Page.enable")
    send("Page.navigate", {"url": VIDEO_URL})
    time.sleep(3)
    
    # Wait for page to load
    for i in range(20):
        result = send("Runtime.evaluate", {
            "expression": "document.readyState",
            "returnByValue": True
        })
        state = result.get("result", {}).get("value", "")
        if state == "complete":
            print("Page loaded!")
            break
        time.sleep(1)
    else:
        print("Warning: page load timeout")
    
    # Evaluate JS
    print("Fetching AI subtitles...")
    result = send("Runtime.evaluate", {
        "expression": code,
        "returnByValue": True,
        "awaitPromise": True
    })
    
    value = result.get("result", {}).get("value", {})
    print(json.dumps(value, ensure_ascii=False, indent=2))
    
    # Save result
    (OUT_DIR / "ai_subtitle_api_result.json").write_text(
        json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    
    # Download subtitles
    for sub in value.get("subtitles", []):
        url = sub.get("subtitle_url", "")
        if url:
            if url.startswith("//"):
                url = "https:" + url
            print(f"Downloading subtitle: {sub['lan_doc']} ({sub['lan']})")
            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                    "Referer": VIDEO_URL,
                }
            )
            with urllib.request.urlopen(req, timeout=30) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
            
            lang = sub.get("lan", "subtitle")
            stem = f"p01_{value.get('cid', '')}_{lang}"
            write_subtitle_files(payload, OUT_DIR, stem, lang)
    
    ws.close()
    print("Done!")

def srt_ts(seconds):
    total_ms = max(0, int(round(float(seconds or 0) * 1000)))
    ms = total_ms % 1000
    total_s = total_ms // 1000
    s = total_s % 60
    total_m = total_s // 60
    h = total_m // 60
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def write_subtitle_files(payload, out_dir, stem, lang):
    body = payload.get("body") or []
    json_path = out_dir / f"{stem}.subtitle.json"
    txt_path = out_dir / f"{stem}.txt"
    srt_path = out_dir / f"{stem}.srt"
    
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    txt_lines = [(item.get("content") or "").strip() for item in body]
    txt_path.write_text("\n".join(line for line in txt_lines if line).rstrip() + "\n", encoding="utf-8")
    
    srt_lines = []
    for i, item in enumerate(body, 1):
        content = (item.get("content") or "").strip()
        if not content:
            continue
        from_ts = item.get("from", 0)
        to_ts = item.get("to", from_ts + 1)
        srt_lines.extend([str(i), f"{srt_ts(from_ts)} --> {srt_ts(to_ts)}", content, ""])
    srt_path.write_text("\n".join(srt_lines).rstrip() + "\n", encoding="utf-8")
    
    print(f"  txt: {len(txt_lines)} lines -> {txt_path}")
    print(f"  srt: {len(srt_lines)//4} blocks -> {srt_path}")

if __name__ == "__main__":
    navigate_and_fetch()
