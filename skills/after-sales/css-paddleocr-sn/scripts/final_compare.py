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


"""PaddleOCR vs 百度 OCR 批量对比 — 最终版

策略：
1. 从数据库查询 50 条已完工服务单
2. 先尝试用 PaddleOCR predict() 直接传 URL（PaddleOCR 内部下载）
3. 如果 PaddleOCR 直连失败，用 Playwright 登录获取 Cookie 再下载
4. 对比 PaddleOCR vs 百度 OCR vs 系统 SN 码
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

# === 环境配置 ===
VENV = r'C:\Users\209548\WorkBuddy\2026-06-04-09-38-42\e\workbuddy-paddle\venv\Lib\site-packages'
os.environ['PADDLE_PDX_CACHE_HOME'] = r'C:\Users\209548\WorkBuddy\2026-06-04-09-38-42\e\workbuddy-paddle\models\.paddlex'
os.environ['PADDLE_PDX_ENABLE_MKLDNN_BYDEFAULT'] = '0'
sys.path.insert(0, VENV)

from paddleocr import PaddleOCR
import pymysql
import requests
import urllib.request
import ssl

# === 配置 ===
DB_CONFIG = {
    'host': 'readonly-cluster-l3.mysql.rds.aliyuncs.com',
    'port': 3306, 'user': 'dev_readonly', 'password': os.environ.get('CSS_DB_READONLY_PWD'),
    'database': 'dospaas', 'charset': 'utf8mb4', 'connect_timeout': 30
}

CSS_DOMAIN = 'https://css.vanward.com'
SAMPLE_SIZE = 50
DOWNLOAD_DIR = r'C:\Users\209548\.workbuddy\skills\css-paddleocr-sn\downloaded_images'
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

SN_PATTERN = re.compile(r'\d{20,30}')

# ============================================================================
# 第1步：查询数据库
# ============================================================================
def query_orders(limit=100):
    print("[1/5] 查询数据库...")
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
                            full = fp if fp.startswith('http') else f"{CSS_DOMAIN}{fp}"
                            urls.append(full)
                except: pass
                if urls:
                    data.append({
                        'id': r[0], 'name': r[1], 'model': r[2],
                        'sn': r[3], 'baidu': r[5], 'time': str(r[6]),
                        'urls': urls
                    })
            print(f"  查询到 {len(data)} 条有效数据（有图片URL）")
            return data
    finally:
        conn.close()

# ============================================================================
# 第2步：尝试多种方式下载图片
# ============================================================================
def download_attempts(url, idx):
    """尝试多种方式下载图片，返回本地路径或 None"""
    fname = f"sample_{idx:03d}.jpg"
    local = os.path.join(DOWNLOAD_DIR, fname)
    
    # 方式1：requests + SSL 忽略
    try:
        r = requests.get(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0',
            'Referer': CSS_DOMAIN + '/'
        }, timeout=15, verify=False)
        if r.status_code == 200 and len(r.content) > 500:
            with open(local, 'wb') as f: f.write(r.content)
            return local, 'requests'
    except Exception as e:
        pass
    
    # 方式2：urllib + SSL 忽略
    try:
        ctx = ssl.create_default_context()
        ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0'
        })
        resp = urllib.request.urlopen(req, timeout=15, context=ctx)
        data = resp.read()
        if len(data) > 500:
            with open(local, 'wb') as f: f.write(data)
            return local, 'urllib'
    except Exception as e:
        pass
    
    # 方式3：http 协议（非 https）
    if url.startswith('https://'):
        http_url = url.replace('https://', 'http://', 1)
        try:
            r = requests.get(http_url, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0',
            }, timeout=15, verify=False)
            if r.status_code == 200 and len(r.content) > 500:
                with open(local, 'wb') as f: f.write(r.content)
                return local, 'http'
        except: pass
    
    return None, None

# ============================================================================
# 第3步：PaddleOCR 识别
# ============================================================================
def extract_sn(texts, scores):
    for text, score in zip(texts, scores):
        m = SN_PATTERN.search(text)
        if m and score > 0.8:
            return m.group(), score
    # 放宽条件：找最长数字串
    best, best_score = None, 0
    for text, score in zip(texts, scores):
        nums = re.findall(r'\d{10,}', text)
        for n in nums:
            if len(n) > len(best or '') and score > best_score:
                best, best_score = n, score
    return best, best_score

# ============================================================================
# 主流程
# ============================================================================
def main():
    print("=" * 70)
    print("  PaddleOCR vs 百度 OCR 批量对比（50 样本）")
    print("=" * 70)
    
    # [1] 查询
    orders = query_orders(limit=200)
    orders = orders[:SAMPLE_SIZE]
    print(f"  实际测试: {len(orders)} 样本\n")
    
    # [2] 初始化 PaddleOCR
    print("[2/5] 初始化 PaddleOCR (en)...")
    ocr = PaddleOCR(lang='en')
    print("  初始化完成\n")
    
    # [3] 逐个下载 + 识别
    print(f"[3/5] 下载图片 + PaddleOCR 识别...")
    results = []
    dl_ok = 0; dl_fail = 0; ocr_ok = 0; ocr_fail = 0
    
    for i, order in enumerate(orders):
        print(f"\n--- 样本 {i+1}/{len(orders)} (ID={order['id']}) ---")
        print(f"  产品: {order['name'][:30]}")
        print(f"  系统SN: {order['sn']}")
        print(f"  百度OCR: {order['baidu']}")
        
        # 尝试下载
        local_path = None
        method = None
        for url in order['urls']:
            local_path, method = download_attempts(url, i+1)
            if local_path:
                break
        
        if not local_path:
            print(f"  [FAIL] 下载失败（所有方式）")
            dl_fail += 1
            continue
        
        dl_ok += 1
        print(f"  下载成功 ({method}): {os.path.basename(local_path)}")
        
        # PaddleOCR 识别
        try:
            t0 = time.time()
            r = ocr.predict(local_path)[0]
            elapsed = time.time() - t0
            
            texts = r.get('rec_texts', [])
            scores = r.get('rec_scores', [])
            sn, conf = extract_sn(texts, scores)
            
            paddle_vs_system = (sn == order['sn'])
            paddle_vs_baidu  = (sn == order['baidu'])
            baidu_vs_system  = (order['baidu'] == order['sn'])
            
            print(f"  PaddleOCR: {sn or 'N/A'} ({conf:.1%})")
            print(f"  全量文本: {' | '.join(texts[:5])}")
            print(f"  Paddle vs 系统: {'MATCH' if paddle_vs_system else 'MISMATCH'}")
            print(f"  Paddle vs 百度: {'MATCH' if paddle_vs_baidu else 'MISMATCH'}")
            print(f"  百度 vs 系统: {'MATCH' if baidu_vs_system else 'MISMATCH'}")
            print(f"  耗时: {elapsed:.1f}s")
            
            results.append({
                'idx': i+1, 'order_id': order['id'],
                'product': order['name'], 'system_sn': order['sn'],
                'baidu_ocr': order['baidu'], 'paddle_sn': sn,
                'confidence': round(conf, 4),
                'paddle_vs_system': paddle_vs_system,
                'paddle_vs_baidu': paddle_vs_baidu,
                'baidu_vs_system': baidu_vs_system,
                'time': round(elapsed, 2), 'method': method
            })
            ocr_ok += 1
            
        except Exception as e:
            print(f"  [FAIL] PaddleOCR 识别出错: {str(e)[:80]}")
            ocr_fail += 1
    
    # [4] 统计
    print("\n" + "=" * 70)
    print("  [4/5] 统计结果")
    print("=" * 70)
    n = len(results)
    if n == 0:
        print("\n  [ERROR] 没有成功的测试结果！所有图片下载失败。")
        print("  可能原因: CSS 系统图片需要登录态 Token")
        return
    
    avg_t = sum(r['time'] for r in results) / n
    paddle_ok = sum(1 for r in results if r['paddle_vs_system'])
    baidu_ok  = sum(1 for r in results if r['baidu_vs_system'])
    both_ok   = sum(1 for r in results if r['paddle_vs_system'] and r['baidu_vs_system'])
    paddle_better = sum(1 for r in results if r['paddle_vs_system'] and not r['baidu_vs_system'])
    baidu_better  = sum(1 for r in results if not r['paddle_vs_system'] and r['baidu_vs_system'])
    
    print(f"\n  样本统计:")
    print(f"    总样本: {len(orders)}, 下载成功: {dl_ok}, 下载失败: {dl_fail}")
    print(f"    识别成功: {ocr_ok}, 识别失败: {ocr_fail}")
    print(f"    有效对比样本: {n}")
    print(f"    平均识别耗时: {avg_t:.1f}s")
    
    print(f"\n  ┌─────────────────────────┬───────┬─────────┐")
    print(f"  │ 指标                    │ 匹配数 │ 匹配率   │")
    print(f"  ├─────────────────────────┼───────┼─────────┤")
    print(f"  │ PaddleOCR vs 系统SN     │ {paddle_ok:>4}/{n:<4}│ {paddle_ok/n*100:>6.2f}% │")
    print(f"  │ 百度OCR vs 系统SN       │ {baidu_ok:>4}/{n:<4}│ {baidu_ok/n*100:>6.2f}% │")
    print(f"  └─────────────────────────┴───────┴─────────┘")
    
    diff = paddle_ok/n*100 - baidu_ok/n*100
    print(f"\n  准确率差异: PaddleOCR - 百度OCR = {diff:+.2f}%")
    
    print(f"\n  深度分析:")
    print(f"    两者都正确: {both_ok}/{n} ({both_ok/n*100:.1f}%)")
    print(f"    PaddleOCR 更好: {paddle_better}/{n} ({paddle_better/n*100:.1f}%)")
    print(f"    百度OCR 更好: {baidu_better}/{n} ({baidu_better/n*100:.1f}%)")
    
    # 结论
    print(f"\n  === 结论 ===")
    if diff >= 0:
        print(f"  PaddleOCR 准确率 {('高于' if diff > 0 else '等于')} 百度OCR")
        print(f"  → 可以考虑用 PaddleOCR 替代百度OCR（降本）")
    else:
        print(f"  百度OCR 准确率更高 {abs(diff):.2f}%")
        print(f"  → 建议保留百度OCR，PaddleOCR 作为备选")
    
    # [5] 保存
    print(f"\n[5/5] 保存结果...")
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_json = os.path.join(DOWNLOAD_DIR, f'comparison_{ts}.json')
    out_md   = os.path.join(DOWNLOAD_DIR, f'comparison_{ts}.md')
    
    with open(out_json, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    # 生成 Markdown 报告
    md = f"""# PaddleOCR vs 百度OCR 对比报告

> 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
> 测试样本: {n} 张 SN 码图片

## 总体结果

| 指标 | PaddleOCR | 百度OCR | 差异 |
|------|:--:|:--:|:--:|
| 匹配率 (vs 系统SN) | {paddle_ok/n*100:.2f}% | {baidu_ok/n*100:.2f}% | {diff:+.2f}% |
| 平均识别时间 | {avg_t:.1f}s | 秒级(云端) | - |

## 深度分析

| 分类 | 数量 | 占比 |
|------|------|------|
| 两者都正确 | {both_ok} | {both_ok/n*100:.1f}% |
| PaddleOCR 更好 | {paddle_better} | {paddle_better/n*100:.1f}% |
| 百度OCR 更好 | {baidu_better} | {baidu_better/n*100:.1f}% |

## 结论

{'✅ PaddleOCR 准确率**不低于**百度OCR，可以考虑替代（降本）' if diff >= 0 else '⚠️ 百度OCR 准确率更高，建议保留百度OCR'}

## 详细数据

| # | 订单ID | 产品 | 系统SN | 百度OCR | PaddleOCR | 置信度 | Paddle正确 | 百度正确 |
|---|--------|------|--------|---------|-----------|--------|:--:|:--:|
"""
    for r in results:
        md += f"| {r['idx']} | {r['order_id']} | {r['product'][:15]} | {r['system_sn']} | {r['baidu_ocr'][:20]} | {r['paddle_sn'] or 'N/A'} | {r['confidence']:.1%} | {'✓' if r['paddle_vs_system'] else '✗'} | {'✓' if r['baidu_vs_system'] else '✗'} |\n"
    
    with open(out_md, 'w', encoding='utf-8') as f:
        f.write(md)
    
    print(f"  JSON: {out_json}")
    print(f"  Markdown: {out_md}")
    print("\n" + "=" * 70)
    print("  完成！")
    print("=" * 70)
    
    return results

if __name__ == '__main__':
    main()
