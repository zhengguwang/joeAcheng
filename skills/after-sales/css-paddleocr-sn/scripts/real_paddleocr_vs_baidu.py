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


"""真正的 PaddleOCR vs 百度 OCR 批量对比测试

测试策略：
1. 从数据库查询 50-100 张已完工服务单的 SN 码照片
2. 尝试从多个域名下载图片（因为 CSS 系统需要登录态）
3. 对下载成功的图片运行 PaddleOCR
4. 对比 PaddleOCR vs 百度 OCR vs 系统 SN 码的匹配情况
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
import requests
import pymysql

# ===== 自动加载压缩中间件 (COMPRESS-001) =====
sys.path.insert(0, r'C:\Users\209548\.workbuddy\skills\compression-middleware\scripts')
from middleware import compress_if_needed, get_compressor
compressor = get_compressor()
# ==============================================

# === 环境配置 ===
VENV = r'C:\Users\209548\WorkBuddy\2026-06-04-09-38-42\e\workbuddy-paddle\venv\Lib\site-packages'
sys.path.insert(0, VENV)

from paddleocr import PaddleOCR

# === 数据库配置 ===
DB_CONFIG = {
    'host': 'readonly-cluster-l3.mysql.rds.aliyuncs.com',
    'port': 3306,
    'user': 'dev_readonly',
    'password': os.environ.get('CSS_DB_READONLY_PWD'),
    'database': 'dospaas',
    'charset': 'utf8mb4',
    'connect_timeout': 30
}

# === 配置 ===
SAMPLE_SIZE = 50  # 下载测试数量
DOWNLOAD_DIR = r'C:\Users\209548\.workbuddy\skills\css-paddleocr-sn\test_images_real'
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# 可能的域名（按优先级排序）
DOMAINS = [
    'https://css.vanward.com',
    'https://www.vanward.com',
    'https://img.vanward.com',
    'https://oss.vanward.com',
]

# SN 码正则（20-30 位数字）
SN_PATTERN = re.compile(r'\d{20,30}')

# === 数据库查询 ===
def query_service_orders(limit=100):
    """查询最近已完工服务单的 SN 码照片"""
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
              AND ocr_sn != chan_pin_sn_ma  -- 只取不匹配的样本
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

# === 下载图片 ===
def download_image(file_path, output_dir):
    """下载图片并保存（带登录态 Cookie）"""
    if not file_path:
        return None
    
    # 生成文件名
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    unique_id = os.urandom(4).hex()
    filename = f"order_{timestamp}_{unique_id}.jpg"
    local_path = os.path.join(output_dir, filename)
    
    # 尝试多个域名
    for domain in DOMAINS:
        try:
            # 构建完整 URL
            if file_path.startswith('http'):
                full_url = file_path
            else:
                full_url = f"{domain}{file_path}"
            
            # 模拟浏览器请求（关键：需要真实的登录态 Cookie）
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8',
                'Referer': f'{domain}/',
            }
            
            # 如果有 CSS 系统的 Cookie，可以加在这里
            # cookies = {'JSESSIONID': 'your_session_id'}
            
            response = requests.get(full_url, headers=headers, timeout=10, verify=False)
            
            if response.status_code == 200:
                # 验证是否是图片
                content_type = response.headers.get('Content-Type', '')
                if 'image' in content_type.lower():
                    with open(local_path, 'wb') as f:
                        f.write(response.content)
                    print(f"  [OK] {domain} -> {filename}")
                    return local_path
                else:
                    print(f"  [WARN] {domain} 返回非图片：{content_type}")
            else:
                print(f"  [WARN] {domain} 返回状态码：{response.status_code}")
                
        except Exception as e:
            print(f"  [WARN] {domain} 请求失败：{str(e)[:50]}")
            continue
    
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
    print("  真正的 PaddleOCR vs 百度 OCR 批量对比测试")
    print("=" * 70)
    
    # 初始化 PaddleOCR
    print("\n初始化 PaddleOCR...")
    ocr = PaddleOCR(lang='en')
    
    # 查询数据库
    print(f"\n查询数据库（随机抽取 {SAMPLE_SIZE} 张不匹配样本）...")
    order_data = query_service_orders(limit=SAMPLE_SIZE * 2)  # 多查一些以防下载失败
    print(f"查询到 {len(order_data)} 条数据")
    
    if len(order_data) == 0:
        print("没有找到符合条件的数据")
        return
    
    # 下载并测试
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
        
        local_path = download_image(img_url, DOWNLOAD_DIR)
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
        
        # 详细分析
        print(f"\n=== 深度分析 ===")
        both_correct = sum(1 for r in results 
                          if r['paddle_vs_system'] and r['baidu_vs_system'])
        both_wrong = sum(1 for r in results 
                        if not r['paddle_vs_system'] and not r['baidu_vs_system'])
        paddle_better = sum(1 for r in results 
                           if r['paddle_vs_system'] and not r['baidu_vs_system'])
        baidu_better = sum(1 for r in results 
                          if not r['paddle_vs_system'] and r['baidu_vs_system'])
        
        print(f"两者都正确：{both_correct}/{n} ({both_correct/n*100:.2f}%)")
        print(f"两者都错误：{both_wrong}/{n} ({both_wrong/n*100:.2f}%)")
        print(f"PaddleOCR 更好：{paddle_better}/{n} ({paddle_better/n*100:.2f}%)")
        print(f"百度 OCR 更好：{baidu_better}/{n} ({baidu_better/n*100:.2f}%)")
        
        # 保存结果
        output_file = rf'{DOWNLOAD_DIR}\paddleocr_vs_baidu_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(f"\n结果已保存至：{output_file}")
    else:
        print("\n[ERROR] 没有成功的测试结果")

if __name__ == "__main__":
    main()
