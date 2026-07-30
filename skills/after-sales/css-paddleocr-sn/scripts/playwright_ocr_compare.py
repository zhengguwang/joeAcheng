#!/usr/bin/env python
# 本地凭据加载（不写明文到代码，从 .env 读取）
def _load_local_creds():
    import os
    p = os.path.expanduser('~/.workbuddy/credentials/.env')
    if os.path.exists(p):
        for line in open(p, encoding='utf-8'):
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                k, v = line.split('=', 1)
                os.environ.setdefault(k.strip(), v.strip())
_load_local_creds()


"""Playwright 浏览器登录 CSS → 下载图片 → PaddleOCR 识别 → 对比

核心思路：Playwright 启动真实 Chromium 浏览器，不会被 WAF 拦截。
流程：
1. Playwright 打开 CSS 登录页
2. 填入账号密码，点击登录
3. 提取登录态 Cookie
4. 用 Cookie 逐个请求图片 URL 下载到本地
5. PaddleOCR 识别 → 与百度 OCR 对比
"""
import os, sys, re, json, time


# 本地凭据加载：环境变量缺失时从 ~/.workbuddy/credentials/.env 读取（不写明文到代码）
if not os.environ.get('CSS_DB_READONLY_PWD'):
    _env_file = os.path.join(os.path.expanduser('~'), '.workbuddy', 'credentials', '.env')
    try:
        with open(_env_file, encoding='utf-8') as _ef:
            for _ln in _ef:
                _ln = _ln.strip()
                if _ln and not _ln.startswith('#') and '=' in _ln:
                    _k, _v = _ln.split('=', 1)
                    os.environ.setdefault(_k.strip(), _v.strip().strip('"').strip("'"))
    except FileNotFoundError:
        pass
from datetime import datetime

# ===== 自动加载压缩中间件 (COMPRESS-001) =====
sys.path.insert(0, r'C:\Users\209548\.workbuddy\skills\compression-middleware\scripts')
from middleware import compress_if_needed, get_compressor
compressor = get_compressor()
# ==============================================

# === 环境 ===
VENV = r'C:\Users\209548\WorkBuddy\2026-06-04-09-38-42\e\workbuddy-paddle\venv\Lib\site-packages'
os.environ['PADDLE_PDX_CACHE_HOME'] = r'C:\Users\209548\WorkBuddy\2026-06-04-09-38-42\e\workbuddy-paddle\models\.paddlex'
os.environ['PADDLE_PDX_ENABLE_MKLDNN_BYDEFAULT'] = '0'
sys.path.insert(0, VENV)

from paddleocr import PaddleOCR
from playwright.sync_api import sync_playwright
import pymysql
import requests

# === 配置 ===
CSS_URL = 'http://css.vanward.com'
USERNAME = '209548'
PASSWORD = 'aaWANhe.1234568999'
SAMPLE_SIZE = 50
DOWNLOAD_DIR = r'C:\Users\209548\.workbuddy\skills\css-paddleocr-sn\downloaded_images'
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

DB_CONFIG = {
    'host': 'readonly-cluster-l3.mysql.rds.aliyuncs.com',
    'port': 3306, 'user': 'dev_readonly', 'password': os.environ.get('CSS_DB_READONLY_PWD'),
    'database': 'dospaas', 'charset': 'utf8mb4', 'connect_timeout': 30
}

SN_PATTERN = re.compile(r'\d{20,30}')

# ====================================================================
# 步骤1：Playwright 登录 CSS 系统
# ====================================================================
def playwright_login():
    print("=" * 70)
    print("  [1/5] Playwright 登录 CSS 系统")
    print("=" * 70)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={'width': 1400, 'height': 900},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0'
        )
        page = context.new_page()
        
        try:
            # 打开登录页
            print(f"\n  访问: {CSS_URL}")
            page.goto(CSS_URL, timeout=60000, wait_until='networkidle')
            
            # SPA 应用需要等 JS 渲染
            print("  等待 JS 渲染（15秒）...")
            page.wait_for_timeout(15000)
            
            # 保存登录页截图
            page.screenshot(path=os.path.join(DOWNLOAD_DIR, 'css_login_page.png'))
            print("  登录页截图已保存")
            
            # 打印页面用于调试
            html = page.content()
            print(f"  页面长度: {len(html)} 字符")
            
            # 检查是否有 iframe（登录表单可能在 iframe 里）
            iframes = page.query_selector_all('iframe')
            print(f"  页面上有 {len(iframes)} 个 iframe")
            
            # 尝试各种登录表单选择器
            username_el = None
            password_el = None
            login_btn   = None
            
            # 策略0：检查所有可见的 input（包括 iframe 内）
            all_inputs = page.query_selector_all('input')
            if not all_inputs:
                # 可能在 iframe 里
                for iframe in iframes:
                    try:
                        frame = iframe.content_frame()
                        if frame:
                            frame_inputs = frame.query_selector_all('input')
                            if frame_inputs:
                                print(f"  在 iframe 中找到 {len(frame_inputs)} 个 input")
                                # 在 iframe 里找
                                for inp in frame_inputs:
                                    tp = inp.get_attribute('type') or ''
                                    if tp in ('text', '') and not username_el:
                                        username_el = inp
                                    elif tp == 'password' and not password_el:
                                        password_el = inp
                                if username_el and password_el:
                                    break
                    except:
                        pass
            
            if not all_inputs:
                all_inputs = page.query_selector_all('input')
            
            print(f"  找到 {len(all_inputs) if all_inputs else 0} 个 input 元素")
            
            if all_inputs:
                for inp in all_inputs:
                    try:
                        tp = inp.get_attribute('type') or ''
                        nm = inp.get_attribute('name') or ''
                        ph = inp.get_attribute('placeholder') or ''
                        idd = inp.get_attribute('id') or ''
                        cl = inp.get_attribute('class') or ''
                        print(f"    input: type={tp}, name={nm}, id={idd}, class={cl[:20]}, placeholder={ph[:30]}")
                        
                        if tp in ('text', '') and not username_el:
                            username_el = inp
                        elif tp == 'password' and not password_el:
                            password_el = inp
                    except:
                        pass
            
            # 策略2：如果上面没找到，用选择器
            if not username_el:
                for s in ['input[name="username"]', 'input[id="username"]', 
                          'input[placeholder*="用户名"]', 'input[placeholder*="账号"]',
                          'input[type="text"]:first-of-type']:
                    el = page.query_selector(s)
                    if el:
                        username_el = el
                        break
            
            if not password_el:
                for s in ['input[name="password"]', 'input[id="password"]',
                          'input[placeholder*="密码"]', 'input[type="password"]']:
                    el = page.query_selector(s)
                    if el:
                        password_el = el
                        break
            
            # 策略3：查找登录按钮
            for s in ['button[type="submit"]', 'button:has-text("登录")', 
                      'button:has-text("登 录")', 'input[type="submit"]',
                      'a:has-text("登录")', 'button.btn-submit', 'button.login-btn']:
                el = page.query_selector(s)
                if el:
                    login_btn = el
                    break
            
            # 如果还没找到按钮，找所有 button
            if not login_btn:
                btns = page.query_selector_all('button')
                for b in btns:
                    try:
                        txt = b.inner_text().strip()
                        print(f"    button: text={txt[:20]}")
                        if '登录' in txt or 'submit' in txt.lower() or txt == '':
                            login_btn = b
                            break
                    except:
                        pass
            
            if not username_el or not password_el:
                print(f"\n  [ERROR] 未找到表单元素!")
                print(f"  username_el: {username_el}")
                print(f"  password_el: {password_el}")
                browser.close()
                return None
            
            print(f"\n  找到登录元素:")
            print(f"    用户名: {username_el.evaluate('el => el.outerHTML')[:80]}")
            print(f"    密码框: {password_el.evaluate('el => el.outerHTML')[:80]}")
            print(f"    登录按钮: {login_btn.evaluate('el => el.outerHTML')[:80] if login_btn else '未找到'}")
            
            # 填入账号密码
            print(f"\n  填入账号: {USERNAME}")
            username_el.click()
            username_el.fill(USERNAME)
            page.wait_for_timeout(500)
            
            password_el.click()
            password_el.fill(PASSWORD)
            page.wait_for_timeout(500)
            
            # 点击登录
            print("  点击登录按钮...")
            if login_btn:
                login_btn.click()
            else:
                password_el.press('Enter')
            
            page.wait_for_timeout(5000)
            
            # 检查是否登录成功
            current_url = page.url
            print(f"  登录后 URL: {current_url}")
            
            # 截图看结果
            page.screenshot(path=os.path.join(DOWNLOAD_DIR, 'css_after_login.png'))
            
            # 检查是否有错误提示或登录失败
            error_texts = page.query_selector_all('.error, .error-msg, .alert, .el-message--error')
            if error_texts:
                for e in error_texts:
                    print(f"  [WARN] 错误提示: {e.inner_text()}")
            
            # 获取所有 Cookie
            cookies = context.cookies()
            print(f"\n  获取到 {len(cookies)} 个 Cookie:")
            cookie_dict = {}
            for c in cookies:
                print(f"    {c['name']}: {c['value'][:30]}...")
                cookie_dict[c['name']] = c['value']
            
            # 保存 Cookie
            with open(os.path.join(DOWNLOAD_DIR, 'css_cookies.json'), 'w') as f:
                json.dump(cookie_dict, f, ensure_ascii=False, indent=2)
            
            browser.close()
            return cookie_dict, cookies
            
        except Exception as e:
            print(f"\n  [ERROR] 登录异常: {e}")
            page.screenshot(path=os.path.join(DOWNLOAD_DIR, 'css_error.png'))
            browser.close()
            return None, None

# ====================================================================
# 步骤2：查询数据库
# ====================================================================
def query_orders(limit=100):
    print("\n" + "=" * 70)
    print("  [2/5] 查询数据库")
    print("=" * 70)
    
    conn = pymysql.connect(**DB_CONFIG)
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id, chan_pin_ming_cheng, chan_pin_xing_hao,
                       chan_pin_sn_ma, sn_ma_zhao_pian, ocr_sn, input_time
                FROM dos_order_fu_wu_dan_chan_pin_ming_xi
                WHERE fu_wu_jie_guo = 'wanChengFuWu'
                  AND chan_pin_sn_ma IS NOT NULL AND ocr_sn IS NOT NULL AND ocr_sn != ''
                  AND sn_ma_zhao_pian IS NOT NULL
                ORDER BY RAND()
                LIMIT %s
            """, (limit,))
            rows = cur.fetchall()
            data = []
            for r in rows:
                urls = []
                try:
                    photos = json.loads(r[4]) if isinstance(r[4], str) else r[4]
                    for p in photos:
                        fp = p.get('filePath') or p.get('url')
                        if fp:
                            full = fp if fp.startswith('http') else f"https://css.vanward.com{fp}"
                            urls.append(full)
                except:
                    pass
                if urls:
                    data.append({
                        'id': r[0], 'name': r[1], 'model': r[2],
                        'sn': r[3], 'baidu': r[5], 'time': str(r[6]), 'urls': urls
                    })
            print(f"  查询到 {len(data)} 条数据")
            return data
    finally:
        conn.close()

# ====================================================================
# 步骤3：用 Cookie 下载图片
# ====================================================================
def download_with_cookie(url, filename, cookie_dict):
    """使用 Cookie 下载图片"""
    local = os.path.join(DOWNLOAD_DIR, filename)
    
    try:
        # 方式1：requests + Cookie
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0',
            'Referer': 'https://css.vanward.com/',
            'Accept': 'image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8',
        }
        r = requests.get(url, headers=headers, cookies=cookie_dict, timeout=15, verify=False)
        if r.status_code == 200 and 'image' in r.headers.get('Content-Type', ''):
            with open(local, 'wb') as f:
                f.write(r.content)
            return local, 'cookie'
    except:
        pass
    
    return None, None

# ====================================================================
# 步骤4：PaddleOCR 识别
# ====================================================================
def extract_sn(texts, scores):
    for text, score in zip(texts, scores):
        m = SN_PATTERN.search(text)
        if m and score > 0.8:
            return m.group(), score
    best, best_score = None, 0
    for text, score in zip(texts, scores):
        nums = re.findall(r'\d{10,}', text)
        for n in nums:
            if len(n) > len(best or '') and score > best_score:
                best, best_score = n, score
    return best, best_score

# ====================================================================
# 步骤5：统计 & 输出
# ====================================================================
def main():
    print("\n" + "=" * 70)
    print("  PaddleOCR vs 百度OCR 批量对比（Playwright登录方案）")
    print("=" * 70)
    
    # [1] 登录
    cookie_dict, cookies = playwright_login()
    if not cookie_dict:
        print("\n[ERROR] 登录失败，流程终止")
        return
    
    # [2] 查询
    orders = query_orders(limit=200)
    orders = orders[:SAMPLE_SIZE]
    
    # [3] 初始化 PaddleOCR
    print(f"\n[3/5] 初始化 PaddleOCR (en) ...")
    ocr = PaddleOCR(lang='en')
    print("  初始化完成")
    
    # [4] 下载 + 识别
    print(f"\n[4/5] 下载图片 + 识别 ...")
    results = []
    dl_ok, dl_fail, ocr_fail = 0, 0, 0
    
    for i, order in enumerate(orders):
        print(f"\n--- {i+1}/{len(orders)} (ID={order['id']}) {order['name'][:20]} ---")
        print(f"  系统SN: {order['sn']}")
        print(f"  百度OCR: {order['baidu']}")
        
        # 下载
        local = None
        for url in order['urls']:
            local, method = download_with_cookie(url, f"sample_{i+1:03d}.jpg", cookie_dict)
            if local:
                break
        
        if not local:
            print(f"  [FAIL] 下载失败")
            dl_fail += 1
            continue
        
        dl_ok += 1
        print(f"  下载成功: {os.path.basename(local)}")
        
        # PaddleOCR
        try:
            t0 = time.time()
            r = ocr.predict(local)[0]
            elapsed = time.time() - t0
            
            texts = r.get('rec_texts', [])
            scores = r.get('rec_scores', [])
            sn, conf = extract_sn(texts, scores)
            
            p_vs_sys = (sn == order['sn'])
            p_vs_bd  = (sn == order['baidu'])
            b_vs_sys = (order['baidu'] == order['sn'])
            
            print(f"  PaddleOCR: {sn or 'N/A'} ({conf:.1%})")
            print(f"  Paddle=系统: {'✓' if p_vs_sys else '✗'} | Paddle=百度: {'✓' if p_vs_bd else '✗'} | 百度=系统: {'✓' if b_vs_sys else '✗'}")
            print(f"  耗时: {elapsed:.1f}s | 文本: {' | '.join(texts[:3])}")
            
            results.append({
                'idx': i+1, 'id': order['id'], 'product': order['name'],
                'system_sn': order['sn'], 'baidu_ocr': order['baidu'],
                'paddle_sn': sn, 'confidence': round(conf, 4),
                'paddle_vs_system': p_vs_sys, 'paddle_vs_baidu': p_vs_bd,
                'baidu_vs_system': b_vs_sys, 'time': round(elapsed, 2)
            })
            
        except Exception as e:
            print(f"  [FAIL] OCR失败: {str(e)[:80]}")
            ocr_fail += 1
    
    # [5] 统计
    print("\n" + "=" * 70)
    print("  [5/5] 统计结果")
    print("=" * 70)
    
    n = len(results)
    if n == 0:
        print("\n  [FAIL] 无成功样本！")
        print(f"  下载成功: {dl_ok}, 下载失败: {dl_fail}, OCR失败: {ocr_fail}")
        print("  请检查 Cookie 是否有效，或查看 downloaded_images/ 目录的截图")
        return
    
    paddle_ok = sum(1 for r in results if r['paddle_vs_system'])
    baidu_ok  = sum(1 for r in results if r['baidu_vs_system'])
    diff = paddle_ok/n*100 - baidu_ok/n*100
    
    print(f"\n  样本: {n} | 下载失败: {dl_fail} | OCR失败: {ocr_fail}")
    print(f"\n  ┌──────────────────────────┬───────┬─────────┐")
    print(f"  │ 指标                     │ 匹配数 │ 匹配率  │")
    print(f"  ├──────────────────────────┼───────┼─────────┤")
    print(f"  │ PaddleOCR vs 系统SN      │ {paddle_ok:>4}/{n:<4}│ {paddle_ok/n*100:>6.2f}% │")
    print(f"  │ 百度OCR vs 系统SN        │ {baidu_ok:>4}/{n:<4}│ {baidu_ok/n*100:>6.2f}% │")
    print(f"  └──────────────────────────┴───────┴─────────┘")
    print(f"\n  差异: PaddleOCR - 百度OCR = {diff:+.2f}%")
    
    # 保存
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out = os.path.join(DOWNLOAD_DIR, f'result_{ts}.json')
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    # 结论
    print(f"\n  === 结论 ===")
    if diff >= 0:
        print(f"  ✅ PaddleOCR 准确率不低于百度OCR，可考虑替代（降本）")
    else:
        print(f"  ⚠️ 百度OCR 准确率更高 {abs(diff):.2f}%")
    
    print(f"\n  结果已保存: {out}")
    return results

if __name__ == '__main__':
    main()
