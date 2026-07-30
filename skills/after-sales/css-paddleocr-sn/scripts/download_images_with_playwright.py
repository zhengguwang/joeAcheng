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


"""使用 Playwright 登录 CSS 系统并批量下载 SN 码图片

流程：
1. 启动 Playwright 浏览器
2. 访问 CSS 系统登录页
3. 输入账号密码登录
4. 提取登录态 Cookie
5. 使用 Cookie 下载 SN 码图片
6. 运行 PaddleOCR 测试
"""
import os, sys, re, json, time, ssl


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
from playwright.sync_api import sync_playwright

# ===== 自动加载压缩中间件 (COMPRESS-001) =====
sys.path.insert(0, r'C:\Users\209548\.workbuddy\skills\compression-middleware\scripts')
from middleware import compress_if_needed, get_compressor
compressor = get_compressor()
# ==============================================

# === 配置 ===
# 请修改为实际的 CSS 系统登录账号
CSS_USERNAME = "209548"  # CSS 系统账号
CSS_PASSWORD = "aaWANhe.1234568999"  # CSS 系统密码

DOWNLOAD_DIR = r'C:\Users\209548\.workbuddy\skills\css-paddleocr-sn\downloaded_images'
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

SAMPLE_SIZE = 20  # 下载测试数量
OUTPUT_JSON = rf'{DOWNLOAD_DIR}\paddleocr_comparison_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'

# 数据库配置
DB_CONFIG = {
    'host': 'readonly-cluster-l3.mysql.rds.aliyuncs.com',
    'port': 3306,
    'user': 'dev_readonly',
    'password': os.environ.get('CSS_DB_READONLY_PWD'),
    'database': 'dospaas',
    'charset': 'utf8mb4',
    'connect_timeout': 30
}

# SN 码正则
SN_PATTERN = re.compile(r'\d{20,30}')

# === 数据库查询 ===
def query_service_orders(limit=100):
    """查询已完工服务单的 SN 码照片"""
    import pymysql
    conn = pymysql.connect(**DB_CONFIG)
    try:
        with conn.cursor() as cursor:
            sql = """
            SELECT 
                id,
                chan_pin_ming_cheng,
                chan_pin_xing_hao,
                chan_pin_sn_ma,
                sn_ma_zhao_pian,
                ocr_sn,
                input_time
            FROM dos_order_fu_wu_dan_chan_pin_ming_xi
            WHERE fu_wu_jie_guo = 'wanChengFuWu'
              AND chan_pin_sn_ma IS NOT NULL
              AND ocr_sn IS NOT NULL
              AND ocr_sn != ''
              AND sn_ma_zhao_pian IS NOT NULL
            ORDER BY RAND()
            LIMIT %s
            """
            cursor.execute(sql, (limit,))
            results = cursor.fetchall()
            
            data = []
            for row in results:
                data.append({
                    'order_id': row[0],
                    'product_name': row[1],
                    'product_model': row[2],
                    'system_sn': row[3],
                    'sn_photo_json': row[4],
                    'baidu_ocr': row[5],
                    'input_time': row[6]
                })
            return data
    finally:
        conn.close()

# === 提取图片 URL ===
def extract_image_urls(sn_photo_json):
    """从 JSON 字符串提取图片 URL（filePath）"""
    try:
        if isinstance(sn_photo_json, str):
            data = json.loads(sn_photo_json)
            return [item.get('filePath') or item.get('url') for item in data if item.get('filePath') or item.get('url')]
        elif isinstance(sn_photo_json, list):
            return [item.get('filePath') or item.get('url') for item in sn_photo_json if item.get('filePath') or item.get('url')]
    except:
        pass
    return []

# === Playwright 登录 ===
def get_css_cookies():
    """使用 Playwright 登录 CSS 系统并提取 Cookie"""
    print("\n" + "=" * 70)
    print("  使用 Playwright 登录 CSS 系统")
    print("=" * 70)
    
    with sync_playwright() as p:
        # 启动浏览器（无头模式）
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        page = context.new_page()
        
        try:
            # 访问 CSS 系统登录页
            print("\n正在访问 CSS 系统登录页...")
            page.goto('http://css.vanward.com', timeout=60000)
            page.wait_for_timeout(5000)
            
            # 截图保存登录页
            page.screenshot(path=os.path.join(DOWNLOAD_DIR, 'login_page.png'))
            print("已保存登录页截图：login_page.png")
            
            # 查找登录表单元素（需要实际查看页面结构）
            print("\n查找登录表单...")
            
            # 打印页面内容用于调试
            page_content = page.content()
            print(f"\n页面内容长度：{len(page_content)} 字符")
            
            # 尝试常见的登录元素选择器
            username_selector = None
            password_selector = None
            submit_selector = None
            
            # 尝试不同的选择器（按优先级排序）
            selectors_to_try = [
                # 常见框架
                {'user': 'input[name="username"]', 'pass': 'input[name="password"]', 'submit': 'button[type="submit"]', 'name': 'name 属性'},
                {'user': 'input[id="username"]', 'pass': 'input[id="password"]', 'submit': 'button[type="submit"]', 'name': 'id 属性'},
                {'user': 'input[name="account"]', 'pass': 'input[name="password"]', 'submit': 'button[type="submit"]', 'name': 'account 名称'},
                # Vue/React 常见
                {'user': 'input[v-model*="username"]', 'pass': 'input[v-model*="password"]', 'submit': 'button', 'name': 'Vue v-model'},
                {'user': 'input[data-testid="username"]', 'pass': 'input[data-testid="password"]', 'submit': 'button', 'name': 'data-testid'},
                # 中文占位符
                {'user': 'input[placeholder*="用户名"]', 'pass': 'input[placeholder*="密码"]', 'submit': 'button', 'name': '中文占位符'},
                {'user': 'input[placeholder*="账号"]', 'pass': 'input[placeholder*="密码"]', 'submit': 'button', 'name': '账号占位符'},
                # 通用
                {'user': 'input[type="text"]', 'pass': 'input[type="password"]', 'submit': 'button', 'name': 'type 属性'},
            ]
            
            found_any = False
            for selectors in selectors_to_try:
                user_el = page.query_selector(selectors['user'])
                pass_el = page.query_selector(selectors['pass'])
                
                if user_el and pass_el:
                    username_selector = selectors['user']
                    password_selector = selectors['pass']
                    submit_selector = selectors['submit']
                    print(f"  ✅ 找到登录元素 ({selectors['name']}):")
                    print(f"     用户名：{selectors['user']}")
                    print(f"     密码：{selectors['pass']}")
                    found_any = True
                    break
                else:
                    print(f"  ❌ 未找到 ({selectors['name']})")
            
            if not found_any:
                print("\n[ERROR] 无法找到登录表单元素")
                print("已保存登录页截图：login_page.png")
                print("\n请手动查看截图，或使用浏览器开发者工具查看表单结构")
                browser.close()
                return None
            
            # 填写账号密码
            print(f"\n正在填写账号密码...")
            page.fill(username_selector, CSS_USERNAME)
            page.fill(password_selector, CSS_PASSWORD)
            
            # 点击登录
            print("正在点击登录按钮...")
            page.click(submit_selector)
            page.wait_for_timeout(5000)
            
            # 检查是否登录成功（通过页面元素或 URL）
            current_url = page.url
            if 'login' in current_url.lower() or 'signin' in current_url.lower():
                print("\n[ERROR] 登录失败，请检查账号密码是否正确")
                page.screenshot(path=os.path.join(DOWNLOAD_DIR, 'login_failed.png'))
                browser.close()
                return None
            
            print("\n登录成功！")
            page.screenshot(path=os.path.join(DOWNLOAD_DIR, 'logged_in.png'))
            
            # 提取 Cookie
            cookies = context.cookies()
            print(f"已提取 {len(cookies)} 个 Cookie")
            
            # 保存 Cookie 到文件
            cookie_file = os.path.join(DOWNLOAD_DIR, 'css_cookies.json')
            with open(cookie_file, 'w', encoding='utf-8') as f:
                json.dump(cookies, f, ensure_ascii=False, indent=2)
            print(f"Cookie 已保存到：{cookie_file}")
            
            browser.close()
            return cookies
            
        except Exception as e:
            print(f"\n[ERROR] 登录过程出错：{str(e)}")
            page.screenshot(path=os.path.join(DOWNLOAD_DIR, 'error_screenshot.png'))
            browser.close()
            return None

# === 使用 Cookie 下载图片 ===
def download_image_with_cookie(file_path, output_dir, cookies):
    """使用 Cookie 下载图片"""
    if not file_path:
        return None
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    unique_id = os.urandom(4).hex()
    filename = f"order_{timestamp}_{unique_id}.jpg"
    local_path = os.path.join(output_dir, filename)
    
    base_url = 'https://css.vanward.com'
    full_url = f"{base_url}{file_path}" if not file_path.startswith('http') else file_path
    
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(cookies=cookies)
            page = context.new_page()
            
            # 下载图片
            response = page.goto(full_url, timeout=30000, wait_until='domcontentloaded')
            
            if response and response.status == 200:
                # 尝试获取图片内容
                content = page.content()
                
                # 如果不是 HTML，可能是图片
                if not content.strip().startswith('<!DOCTYPE') and not content.strip().startswith('<html'):
                    # 保存图片
                    page.screenshot(path=local_path, type='png')
                    if os.path.exists(local_path) and os.path.getsize(local_path) > 1000:  # 文件应该大于 1KB
                        print(f"  [OK] 下载成功：{filename}")
                        browser.close()
                        return local_path
            
            browser.close()
            return None
            
    except Exception as e:
        print(f"  [WARN] 下载失败：{str(e)[:50]}")
        return None

# === SN 码提取 ===
def extract_sn(texts, scores):
    """从 OCR 结果中提取 SN 码"""
    for text, score in zip(texts, scores):
        m = SN_PATTERN.search(text)
        if m and score > 0.8:
            return m.group(), score
    return None, 0

# === 主流程 ===
def main():
    print("=" * 70)
    print("  Playwright 自动化下载 SN 码图片 + PaddleOCR 测试")
    print("=" * 70)
    
    # 第一步：登录获取 Cookie
    cookies = get_css_cookies()
    if not cookies:
        print("\n[ERROR] 无法获取 Cookie，请检查账号密码或登录流程")
        return
    
    # 第二步：查询数据库
    print(f"\n查询数据库（随机抽取 {SAMPLE_SIZE} 个样本）...")
    order_data = query_service_orders(limit=SAMPLE_SIZE * 2)
    print(f"查询到 {len(order_data)} 条数据")
    
    if len(order_data) == 0:
        print("没有找到符合条件的数据")
        return
    
    # 第三步：初始化 PaddleOCR
    print("\n初始化 PaddleOCR...")
    sys.path.insert(0, r'C:\Users\209548\WorkBuddy\2026-06-04-09-38-42\e\workbuddy-paddle\venv\Lib\site-packages')
    from paddleocr import PaddleOCR
    ocr = PaddleOCR(lang='en')
    
    # 第四步：下载并测试
    print(f"\n开始下载并测试...")
    results = []
    success_count = 0
    error_count = 0
    
    for i, order in enumerate(order_data[:SAMPLE_SIZE]):
        print(f"\n--- 样本 #{i+1}/{SAMPLE_SIZE} ---")
        print(f"订单 ID: {order['order_id']}")
        print(f"产品：{order['product_name']} {order['product_model']}")
        print(f"系统 SN: {order['system_sn']}")
        print(f"百度 OCR: {order['baidu_ocr']}")
        
        # 提取图片 URL
        urls = extract_image_urls(order['sn_photo_json'])
        if not urls:
            print("  [FAIL] 无图片 URL")
            error_count += 1
            continue
        
        # 下载第一张图片
        img_url = urls[0]
        print(f"测试图片：{img_url[:60]}...")
        
        local_path = download_image_with_cookie(img_url, DOWNLOAD_DIR, cookies)
        if not local_path or not os.path.exists(local_path):
            print("  [FAIL] 图片下载失败")
            error_count += 1
            continue
        
        print(f"  已下载：{local_path}")
        
        # PaddleOCR 识别
        try:
            start = time.time()
            r = ocr.predict(local_path)[0]
            elapsed = time.time() - start
            
            texts = r.get('rec_texts', [])
            scores = r.get('rec_scores', [])
            
            sn, conf = extract_sn(texts, scores)
            
            # 对比系统 SN
            paddle_vs_system = sn == order['system_sn']
            
            # 对比百度 OCR
            paddle_vs_baidu = sn == order['baidu_ocr']
            
            # 百度 vs 系统
            baidu_vs_system = order['baidu_ocr'] == order['system_sn']
            
            print(f"PaddleOCR: {sn or 'N/A'} ({conf:.1%} 置信度)")
            print(f"Paddle vs 系统：{'[OK]' if paddle_vs_system else '[FAIL]'}")
            print(f"Paddle vs 百度：{'[OK]' if paddle_vs_baidu else '[FAIL]'}")
            print(f"百度 vs 系统：{'[OK]' if baidu_vs_system else '[FAIL]'}")
            print(f"识别耗时：{elapsed:.2f}秒")
            print(f"全量文本：{' | '.join(texts)}")
            
            results.append({
                'sample_id': i+1,
                'order_id': order['order_id'],
                'product': order['product_name'],
                'system_sn': order['system_sn'],
                'baidu_ocr': order['baidu_ocr'],
                'paddle_sn': sn,
                'confidence': float(conf),
                'paddle_vs_system': paddle_vs_system,
                'paddle_vs_baidu': paddle_vs_baidu,
                'baidu_vs_system': baidu_vs_system,
                'time': round(elapsed, 2)
            })
            
            success_count += 1
            
        except Exception as e:
            print(f"  [FAIL] 识别失败：{str(e)}")
            error_count += 1
    
    # === 统计结果 ===
    print("\n" + "=" * 70)
    print("  统计结果")
    print("=" * 70)
    
    n = len(results)
    if n > 0:
        avg_time = sum(r['time'] for r in results) / n
        print(f"\n成功样本数：{n}/{success_count + error_count}")
        print(f"下载失败：{error_count}")
        print(f"平均识别时间：{avg_time:.2f}秒")
        
        # PaddleOCR vs 系统 SN 码
        paddle_sys_match = sum(1 for r in results if r['paddle_vs_system'])
        print(f"\nPaddleOCR vs 系统 SN 码:")
        print(f"  匹配数：{paddle_sys_match}/{n}")
        print(f"  匹配率：{paddle_sys_match/n*100:.2f}%")
        
        # 百度 OCR vs 系统 SN 码
        baidu_sys_match = sum(1 for r in results if r['baidu_vs_system'])
        print(f"\n百度 OCR vs 系统 SN 码:")
        print(f"  匹配数：{baidu_sys_match}/{n}")
        print(f"  匹配率：{baidu_sys_match/n*100:.2f}%")
        
        # PaddleOCR vs 百度 OCR
        paddle_baidu_match = sum(1 for r in results if r['paddle_vs_baidu'])
        print(f"\nPaddleOCR vs 百度 OCR:")
        print(f"  一致数：{paddle_baidu_match}/{n}")
        print(f"  一致率：{paddle_baidu_match/n*100:.2f}%")
        
        print(f"\n准确率差异对比:")
        diff = paddle_sys_match/n*100 - baidu_sys_match/n*100
        print(f"  PaddleOCR - 百度 OCR = {diff:+.2f}%")
        
        if diff > 0:
            print(f"  → PaddleOCR 准确率更高 {diff:.2f}%")
        elif diff < 0:
            print(f"  → 百度 OCR 准确率更高 {abs(diff):.2f}%")
        else:
            print(f"  → 两者准确率相当")
        
        # 保存结果
        with open(OUTPUT_JSON, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(f"\n结果已保存至：{OUTPUT_JSON}")
    else:
        print("\n[ERROR] 没有成功的测试结果")

if __name__ == "__main__":
    # 检查配置
    if CSS_USERNAME == "your_username" or CSS_PASSWORD == "your_password":
        print("\n[ERROR] 请先修改脚本中的 CSS_USERNAME 和 CSS_PASSWORD 配置！")
        sys.exit(1)
    
    main()
