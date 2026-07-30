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


"""下载 CSS 系统 SN 码图片并测试 PaddleOCR 识别"""
import os, sys, re, json, time, urllib.request, ssl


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

# === 环境配置 ===
E_CACHE = r'C:\Users\209548\WorkBuddy\2026-06-04-09-38-42\e\workbuddy-paddle\models\.paddlex'
VENV = r'C:\Users\209548\WorkBuddy\2026-06-04-09-38-42\e\workbuddy-paddle\venv\Lib\site-packages'

# ===== 自动加载压缩中间件 (COMPRESS-001) =====
sys.path.insert(0, r'C:\Users\209548\.workbuddy\skills\compression-middleware\scripts')
from middleware import compress_if_needed, get_compressor
compressor = get_compressor()
# ==============================================

os.environ['PADDLE_PDX_CACHE_HOME'] = E_CACHE
os.environ['PADDLE_PDX_ENABLE_MKLDNN_BYDEFAULT'] = '0'
sys.path.insert(0, VENV)

from paddleocr import PaddleOCR
import pymysql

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
# 尝试多个可能的图片域名
BASE_URLS = [
    "https://www.vanward.com",      # 万和官网
    "https://css.vanward.com",       # CSS 系统
    "https://img.vanward.com",       # 图片服务器
    "https://oss.vanward.com",       # OSS 存储
    "https://files.vanward.com",     # 文件服务器
]
DOWNLOAD_DIR = r'C:\Users\209548\.workbuddy\skills\css-paddleocr-sn\temp_images'
SAMPLE_SIZE = 20  # 下载测试数量

# === SN 码提取 ===
SN_PATTERN = re.compile(r'\d{20,30}')

def extract_sn(texts, scores):
    """从 OCR 结果中提取 20-30 位数字的 SN 码"""
    for text, score in zip(texts, scores):
        m = SN_PATTERN.search(text)
        if m and score > 0.8:
            return m.group(), score
    return None, 0

# === 数据库查询 ===
def query_service_orders(limit=500):
    """查询已完工服务单"""
    conn = pymysql.connect(**DB_CONFIG)
    try:
        with conn.cursor() as cursor:
            sql = """
            SELECT 
                id, chan_pin_ming_cheng, chan_pin_xing_hao, 
                chan_pin_sn_ma, sn_ma_zhao_pian, ocr_sn, input_time
            FROM dos_order_fu_wu_dan_chan_pin_ming_xi
            WHERE fu_wu_jie_guo = 'wanChengFuWu'
              AND chan_pin_sn_ma IS NOT NULL
              AND ocr_sn IS NOT NULL
              AND sn_ma_zhao_pian IS NOT NULL
            ORDER BY input_time DESC
            LIMIT %s
            """
            cursor.execute(sql, (limit,))
            results = cursor.fetchall()
            
            data = []
            for row in results:
                data.append({
                    'id': row[0],
                    'product_name': row[1],
                    'product_model': row[2],
                    'sn_code': row[3],
                    'sn_photo': row[4],
                    'baidu_ocr': row[5],
                    'input_time': row[6]
                })
            return data
    finally:
        conn.close()

# === 提取图片 filePath ===
def extract_file_paths(sn_photo_json):
    """从 JSON 字符串提取 filePath"""
    try:
        if isinstance(sn_photo_json, str):
            data = json.loads(sn_photo_json)
            return [item['filePath'] for item in data if 'filePath' in item]
        elif isinstance(sn_photo_json, list):
            return [item['filePath'] for item in sn_photo_json if 'filePath' in item]
    except:
        pass
    return []

# === 下载图片 ===
def download_image(file_path, output_dir):
    """下载图片并保存（尝试多个域名）"""
    # 生成文件名
    filename = os.path.basename(file_path)
    if not filename or not any(filename.lower().endswith(ext) for ext in ['.png', '.jpg', '.jpeg']):
        filename = f"image_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{os.urandom(4).hex()}.jpg"
    
    # 尝试多个域名
    for base_url in BASE_URLS:
        # 构建完整 URL
        if file_path.startswith('http'):
            full_url = file_path
        else:
            full_url = f"{base_url}{file_path}"
        
        try:
            # 设置请求头模拟浏览器
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Referer': f'{base_url}/',
                'Accept': 'image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8',
            }
            
            req = urllib.request.Request(full_url, headers=headers)
            
            # 下载图片
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            
            response = urllib.request.urlopen(req, timeout=10, context=ctx)
            data = response.read()
            
            # 验证是否是图片
            content_type = response.getheader('Content-Type', '')
            if not any(content_type.startswith(t) for t in ['image/', 'application/octet-stream']):
                print(f"    [WARN] {base_url} 非图片：{content_type}")
                continue
            
            # 保存到本地
            local_path = os.path.join(output_dir, filename)
            with open(local_path, 'wb') as f:
                f.write(data)
            
            print(f"    [OK] 使用域名：{base_url}")
            return local_path
            
        except Exception as e:
            continue  # 继续尝试下一个域名
    
    print(f"  [FAIL] 所有域名下载失败")
    return None

# === PaddleOCR 测试 ===
def test_ocr(ocr, local_path, expected_sn, baidu_ocr):
    """测试 PaddleOCR 识别"""
    try:
        start = time.time()
        r = ocr.predict(local_path)[0]
        elapsed = time.time() - start
        
        texts = r.get('rec_texts', [])
        scores = r.get('rec_scores', [])
        
        sn, conf = extract_sn(texts, scores)
        
        return {
            'sn': sn,
            'confidence': float(conf),
            'texts': texts,
            'time': round(elapsed, 2),
            'paddle_match': sn == expected_sn if sn else False,
            'baidu_match': baidu_ocr == expected_sn
        }
        
    except Exception as e:
        print(f"  ❌ 识别失败：{str(e)}")
        return None

# === 主流程 ===
def main():
    print("=" * 70)
    print("  CSS 系统 SN 码图片下载与 PaddleOCR 测试")
    print("=" * 70)
    
    # 清空临时目录
    if os.path.exists(DOWNLOAD_DIR):
        for f in os.listdir(DOWNLOAD_DIR):
            try:
                os.remove(os.path.join(DOWNLOAD_DIR, f))
            except:
                pass
    
    # 查询数据库
    print("\n1. 查询数据库...")
    order_data = query_service_orders(limit=500)
    print(f"   查询到 {len(order_data)} 条数据")
    
    if len(order_data) == 0:
        print("   ❌ 没有找到数据")
        return
    
    # 初始化 PaddleOCR
    print("\n2. 初始化 PaddleOCR...")
    ocr = PaddleOCR(lang='ch')
    
    # 下载并测试
    print(f"\n3. 下载并测试图片（最多 {SAMPLE_SIZE} 张）...")
    print("-" * 70)
    
    results = []
    success_count = 0
    error_count = 0
    time_sum = 0
    
    for i, order in enumerate(order_data[:SAMPLE_SIZE]):
        # 提取 filePath
        file_paths = extract_file_paths(order['sn_photo'])
        
        if not file_paths:
            error_count += 1
            continue
        
        print(f"\n[{i+1}/{SAMPLE_SIZE}] {order['product_name']} {order['product_model']}")
        print(f"   系统 SN: {order['sn_code']}")
        print(f"   百度 OCR: {order['baidu_ocr']}")
        print(f"   下载路径：{file_paths[0][:60]}...")
        
        # 下载图片
        local_path = download_image(file_paths[0], DOWNLOAD_DIR)
        
        if not local_path:
            print(f"   [FAIL] 图片下载失败")
            error_count += 1
            continue
        
        print(f"   ✅ 图片已保存：{os.path.basename(local_path)}")
        
        # PaddleOCR 识别
        test_result = test_ocr(ocr, local_path, order['sn_code'], order['baidu_ocr'])
        
        if not test_result:
            print(f"   [FAIL] 识别失败")
            error_count += 1
            continue
        
        success_count += 1
        time_sum += test_result['time']
        
        # 显示结果
        print(f"   PaddleOCR: {test_result['sn'] or 'N/A'} ({test_result['confidence']:.1%})")
        print(f"   Paddle vs 系统：{'[OK]' if test_result['paddle_match'] else '[FAIL]'}")
        print(f"   百度 vs 系统：{'[OK]' if test_result['baidu_match'] else '[FAIL]'}")
        print(f"   识别耗时：{test_result['time']:.2f}秒")
        
        results.append({
            'sample_id': i+1,
            'product': order['product_name'],
            'system_sn': order['sn_code'],
            'baidu_ocr': order['baidu_ocr'],
            'paddle_sn': test_result['sn'],
            'confidence': test_result['confidence'],
            'texts': test_result['texts'],
            'paddle_match': test_result['paddle_match'],
            'baidu_match': test_result['baidu_match'],
            'time': test_result['time']
        })
    
    # === 统计结果 ===
    print("\n" + "=" * 70)
    print("  统计结果")
    print("=" * 70)
    
    n = len(results)
    if n > 0:
        avg_time = time_sum / n
        
        # 计算匹配率
        paddle_match = sum(1 for r in results if r['paddle_match'])
        baidu_match = sum(1 for r in results if r['baidu_match'])
        
        print(f"\n【测试样本】")
        print(f"  有效样本数：{n}")
        print(f"  下载成功：{success_count}")
        print(f"  识别成功：{n}")
        print(f"  下载/识别失败：{error_count}")
        print(f"  平均识别时间：{avg_time:.2f}秒")
        
        print(f"\n【准确率对比】")
        print(f"  PaddleOCR vs 系统 SN: {paddle_match}/{n} ({paddle_match/n*100:.2f}%)")
        print(f"  百度 OCR vs 系统 SN: {baidu_match}/{n} ({baidu_match/n*100:.2f}%)")
        
        diff = paddle_match/n*100 - baidu_match/n*100
        print(f"\n  PaddleOCR - 百度 OCR = {diff:+.2f}%")
        
        if diff > 0:
            print(f"  → PaddleOCR 准确率更高，高出 {diff:.2f}%")
        elif diff < 0:
            print(f"  → 百度 OCR 准确率更高，高出 {abs(diff):.2f}%")
        else:
            print(f"  → 两者准确率相当")
        
        # 保存结果
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = rf'{DOWNLOAD_DIR}\ocr_comparison_{timestamp}.json'
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(f"\n  结果已保存至：{output_file}")
    else:
        print("  [FAIL] 没有成功的测试结果")
    
    return results

if __name__ == "__main__":
    main()
