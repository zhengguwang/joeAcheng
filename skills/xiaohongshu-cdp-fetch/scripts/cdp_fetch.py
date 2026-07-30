#!/usr/bin/env python3
"""直接连接页面WebSocket的CDP抓取脚本 v2 — 处理无小红书页面的情况"""
import json, time, os, sys, urllib.request
from datetime import datetime
from websocket import create_connection

# 1. 获取浏览器信息
resp = urllib.request.urlopen("http://localhost:9222/json/version", timeout=5)
version = json.loads(resp.read().decode())

# 2. 获取所有页面
resp = urllib.request.urlopen("http://localhost:9222/json", timeout=5)
pages = json.loads(resp.read().decode())

# 3. 找小红书页面，或使用第一个可用页面
page = None
for p in pages:
    if "creator.xiaohongshu.com" in p.get("url", ""):
        page = p
        break

if not page:
    # 使用第一个普通页面（新标签页），导航到小红书
    for p in pages:
        url = p.get("url", "")
        if p.get("type") == "page" and "extension" not in url and "service-worker" not in url:
            page = p
            break

    if not page:
        print("[ERROR] 没有可用页面")
        sys.exit(1)

page_ws_url = page["webSocketDebuggerUrl"]
page_id = page["id"]
print(f"[INFO] 使用页面: {page.get('title','')[:40]} | {page.get('url','')[:60]}")
print(f"[INFO] 页面WS: {page_ws_url}")

# 4. 直接连接到页面的WebSocket
ws = create_connection(page_ws_url, timeout=30)
msg_id = 0

def cdp_send(method, params=None):
    global msg_id
    msg_id += 1
    ws.send(json.dumps({"id": msg_id, "method": method, "params": params or {}}))
    return msg_id

def cdp_recv(timeout=15):
    ws.settimeout(timeout)
    try: 
        raw = ws.recv()
        return json.loads(raw)
    except: 
        return None

def cdp_call(method, params=None, timeout=15):
    mid = cdp_send(method, params)
    end = time.time() + timeout
    while time.time() < end:
        r = cdp_recv(2)
        if r and r.get("id") == mid:
            return r
    return None

def cdp_eval(js, timeout=15):
    r = cdp_call("Runtime.evaluate", {
        "expression": js,
        "returnByValue": True,
        "awaitPromise": False
    }, timeout=timeout)
    if r and "result" in r and "result" in r["result"]:
        return r["result"]["result"].get("value")
    return None

# 5. 启用Page域
print("[INFO] 启用Page域...")
cdp_call("Page.enable", timeout=5)

# 6. 获取当前URL
url = cdp_eval("window.location.href")
print(f"[INFO] 当前URL: {(url or 'unknown')[:80]}")

# 7. 导航到小红书首页
if not url or "creator.xiaohongshu.com" not in str(url):
    print("[INFO] 导航到小红书首页...")
    cdp_call("Page.navigate", {"url": "https://creator.xiaohongshu.com/new/home"})
    time.sleep(10)  # 等待页面加载
    url = cdp_eval("window.location.href")
    print(f"[INFO] 导航后URL: {(url or 'unknown')[:80]}")

# 8. 检查登录
login_check = cdp_eval("window.location.href.includes('login') || window.location.href.includes('passport')")
body_len = cdp_eval("document.body ? document.body.innerText.length : 0")
print(f"[INFO] 登录页检测: {login_check}, Body长度: {body_len}")

if login_check:
    print("[WARN] 在登录页！")
    is_logged_in = False
else:
    body_text = cdp_eval("document.body ? document.body.innerText.substring(0, 200) : ''")
    print(f"[INFO] Body片段: {(body_text or '')[:150]}")
    is_logged_in = "小澄" in (body_text or "") or "笔记" in (body_text or "") or (body_len or 0) > 500

print(f"[INFO] 登录状态: {'LOGGED_IN' if is_logged_in else 'NOT_LOGGED_IN'}")

today = datetime.now().strftime("%Y-%m-%d")

if is_logged_in:
    # 9. 获取首页完整文本
    print("[INFO] 获取首页文本...")
    home_text = cdp_eval("document.body.innerText") or ""
    print(f"[INFO] 首页文本长度: {len(home_text)}")
    
    # 10. 导航到笔记管理页
    print("[INFO] 导航到笔记管理页...")
    cdp_call("Page.navigate", {"url": "https://creator.xiaohongshu.com/new/note-manager"})
    time.sleep(8)
    
    # 滚动
    for i in range(3):
        cdp_eval("window.scrollTo(0, document.body.scrollHeight)")
        time.sleep(3)
        print(f"[INFO] 滚动第 {i+1}/3 次")
    
    # 11. 获取笔记管理页文本
    print("[INFO] 获取笔记管理页文本...")
    note_text = cdp_eval("document.body.innerText") or ""
    print(f"[INFO] 笔记管理页文本长度: {len(note_text)}")
    
    # 12. 获取HTML源码
    page_html = cdp_eval("document.documentElement.outerHTML") or ""
    print(f"[INFO] HTML长度: {len(page_html)}")
else:
    home_text = cdp_eval("document.body ? document.body.innerText : ''") or ""
    note_text = ""
    page_html = ""

# 13. 保存快照
out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reviews")
os.makedirs(out_dir, exist_ok=True)

snapshot = {
    "统计时间": today,
    "抓取时间": datetime.now().isoformat(),
    "数据来源": "Chrome CDP (direct page WS v2)",
    "当前URL": url,
    "登录状态": "LOGGED_IN" if is_logged_in else "NOT_LOGGED_IN",
    "账号封面文本": home_text[:20000] if home_text else "",
    "笔记管理页文本": note_text[:20000] if note_text else "",
    "page_html": page_html[:5000] if page_html else ""
}

snap_file = os.path.join(out_dir, f"{today}-数据快照-direct.json")
with open(snap_file, "w", encoding="utf-8") as f:
    json.dump(snapshot, f, ensure_ascii=False, indent=2)
print(f"[INFO] 快照已保存: {snap_file}")

# 14. 输出数据摘要
if is_logged_in and note_text:
    print("\n=== 笔记数据摘要 ===")
    lines = note_text.split('\n')
    note_section = False
    for line in lines:
        line = line.strip()
        if "笔记管理" in line or "已发布" in line:
            note_section = True
        if note_section and line and len(line) > 5:
            print(f"  {line[:100]}")
else:
    print("\n=== 未登录，无法获取数据 ===")

ws.close()
print("\n=== DONE ===")
