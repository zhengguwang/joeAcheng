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


"""PaddleOCR SN 码批量准确率对比测试（本地文件方式）"""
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

# === 图片下载目录 ===
DOWNLOAD_DIR = r'C:\Users\209548\.workbuddy\skills\css-paddleocr-sn\temp_images'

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
def query_service_orders(days=7, limit=500):
    """查询最近 N 天的已完工服务单"""
    conn = pymysql.connect(**DB_CONFIG)
    try:
        with conn.cursor() as cursor:
            sql = """
            SELECT 
                id, chan_pin_ming_cheng, chan_pin_xing_hao, 
                chan_pin_sn_ma, sn_ma_zhao_pian, ocr_sn, input_time
            FROM dos_order_fu_wu_dan_chan_pin_ming_xi
            WHERE fu_wu_jie_guo = 'wanChengFuWu'
              AND input_time >= DATE_SUB(NOW(), INTERVAL %s DAY)
              AND chan_pin_sn_ma IS NOT NULL
              AND ocr_sn IS NOT NULL
              AND ocr_sn != ''
              AND sn_ma_zhao_pian IS NOT NULL
            ORDER BY input_time DESC
            LIMIT %s
            """
            cursor.execute(sql, (days, limit))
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
def download_images(file_paths, output_dir):
    """批量下载图片，返回本地路径"""
    os.makedirs(output_dir, exist_ok=True)
    downloaded = []
    
    for fp in file_paths:
        try:
            # 生成文件名
            filename = os.path.basename(fp)
            if not filename or not filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                filename = f"image_{len(downloaded)}.jpg"
            
            local_path = os.path.join(output_dir, filename)
            
            # 检查是否已存在
            if os.path.exists(local_path):
                downloaded.append(local_path)
                continue
            
            # 下载图片
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            
            req = urllib.request.Request(fp, headers={'User-Agent': 'Mozilla/5.0'})
            data = urllib.request.urlopen(req, timeout=30, context=ctx).read()
            
            with open(local_path, 'wb') as f:
                f.write(data)
            
            downloaded.append(local_path)
            
        except Exception as e:
            print(f"下载失败：{fp[:50]}... -> {str(e)}")
    
    return downloaded

# === 主流程 ===
def main(ocr, order_data, sample_size=100):
    """批量 OCR 测试"""
    results = []
    
    # 清空临时目录
    if os.path.exists(DOWNLOAD_DIR):
        for f in os.listdir(DOWNLOAD_DIR):
            os.remove(os.path.join(DOWNLOAD_DIR, f))
    
    print("\n" + "=" * 70)
    print("  PaddleOCR vs Baidu OCR 准确率对比测试（扩大样本）")
    print("=" * 70)
    print(f"数据库样本总量：{len(order_data)}, 实际测试：{min(sample_size, len(order_data))} 样本\n")
    
    # 统计计数器
    paddle_match = 0
    baidu_match = 0
    time_sum = 0
    download_count = 0
    error_count = 0
    
    for i, order in enumerate(order_data[:sample_size]):
        # 提取 filePath
        file_paths = extract_file_paths(order['sn_photo'])
        
        if not file_paths:
            error_count += 1
            if (i+1) % 20 == 0:
                print(f"进度：{i+1}/{sample_size}")
            continue
        
        print(f"\n--- 样本 #{i+1}/{sample_size} ---")
        print(f"产品：{order['product_name']} {order['product_model']}")
        print(f"系统 SN: {order['sn_code']}")
        print(f"百度 OCR: {order['baidu_ocr']}")
        print(f"下载图片：{len(file_paths)} 张")
        
        # 下载图片
        downloaded = download_images(file_paths[:1], DOWNLOAD_DIR)  # 只下载第一张
        
        if not downloaded:
            print("下载失败")
            error_count += 1
            continue
        
        download_count += 1
        
        local_path = downloaded[0]
        print(f"本地文件：{os.path.basename(local_path)}")
        
        try:
            # PaddleOCR 识别
            start = time.time()
            r = ocr.predict(local_path)[0]
            elapsed = time.time() - start
            time_sum += elapsed
            
            texts = r.get('rec_texts', [])
            scores = r.get('rec_scores', [])
            
            sn, conf = extract_sn(texts, scores)
            
            # 对比系统 SN
            paddle_vs_system = (sn == order['sn_code'])
            if paddle_vs_system:
                paddle_match += 1
            
            # 对比百度 OCR
            baidu_vs_system = (order['baidu_ocr'] == order['sn_code'])
            if baidu_vs_system:
                baidu_match += 1
            
            results.append({
                'sample_id': i+1,
                'product': order['product_name'],
                'system_sn': order['sn_code'],
                'baidu_ocr': order['baidu_ocr'],
                'paddle_sn': sn,
                'confidence': float(conf),
                'paddle_match': paddle_vs_system,
                'baidu_match': baidu_vs_system,
                'time': round(elapsed, 2)
            })
            
            print(f"PaddleOCR: {sn or 'N/A'} ({conf:.1%} 置信度)")
            print(f"PaddleOCR vs 系统：{'✓ 匹配' if paddle_vs_system else '✗ 不匹配'}")
            print(f"百度 vs 系统：{'✓ 匹配' if baidu_vs_system else '✗ 不匹配'}")
            print(f"识别耗时：{elapsed:.2f}秒")
            
            if (i+1) % 20 == 0:
                print(f"进度：{i+1}/{sample_size}")
            
        except Exception as e:
            print(f"识别失败：{str(e)}")
            error_count += 1
    
    # === 统计结果 ===
    print("\n" + "=" * 70)
    print("  统计结果")
    print("=" * 70)
    
    n = len(results)
    if n > 0:
        avg_time = time_sum / n
        
        # PaddleOCR 准确率
        paddle_rate = paddle_match / n * 100
        # 百度 OCR 准确率
        baidu_rate = baidu_match / n * 100
        # 差异
        diff = paddle_rate - baidu_rate
        
        print(f"\n【测试样本】")
        print(f"  有效样本数：{n}")
        print(f"  成功下载：{download_count}")
        print(f"  识别失败：{error_count}")
        print(f"  平均识别时间：{avg_time:.2f}秒")
        
        print(f"\n【PaddleOCR 准确率】")
        print(f"  匹配数：{paddle_match}/{n}")
        print(f"  匹配率：{paddle_rate:.2f}%")
        
        print(f"\n【百度 OCR 准确率】")
        print(f"  匹配数：{baidu_match}/{n}")
        print(f"  匹配率：{baidu_rate:.2f}%")
        
        print(f"\n【准确率差异】")
        print(f"  PaddleOCR - 百度 OCR = {diff:+.2f}%")
        
        if diff > 0:
            print(f"  → PaddleOCR 准确率更高，高出 {diff:.2f}%")
        elif diff < 0:
            print(f"  → 百度 OCR 准确率更高，高出 {abs(diff):.2f}%")
        else:
            print(f"  → 两者准确率相当")
        
        # 详细分析
        print(f"\n【深度分析】")
        both_correct = sum(1 for r in results if r['paddle_match'] and r['baidu_match'])
        both_wrong = sum(1 for r in results if not r['paddle_match'] and not r['baidu_match'])
        paddle_better = sum(1 for r in results if r['paddle_match'] and not r['baidu_match'])
        baidu_better = sum(1 for r in results if not r['paddle_match'] and r['baidu_match'])
        
        print(f"  两者都正确：{both_correct}/{n} ({both_correct/n*100:.2f}%)")
        print(f"  两者都错误：{both_wrong}/{n} ({both_wrong/n*100:.2f}%)")
        print(f"  PaddleOCR 更好：{paddle_better}/{n} ({paddle_better/n*100:.2f}%)")
        print(f"  百度 OCR 更好：{baidu_better}/{n} ({baidu_better/n*100:.2f}%)")
    
    # 保存结果
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_file = rf'C:\Users\209548\.workbuddy\skills\css-paddleocr-sn\results\ocr_comparison_{timestamp}.json'
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"\n结果已保存至：{output_file}")
    
    return results


if __name__ == "__main__":
    print("初始化 PaddleOCR...")
    ocr = PaddleOCR(lang='ch')  # 改为中文识别
    
    print("\n查询数据库（最近 7 天数据）...")
    order_data = query_service_orders(days=7, limit=500)
    print(f"查询到 {len(order_data)} 条数据")
    
    if len(order_data) == 0:
        print("没有找到符合条件的数据")
        sys.exit(1)
    
    # 测试 100 个样本
    results = main(ocr, order_data, sample_size=100)
