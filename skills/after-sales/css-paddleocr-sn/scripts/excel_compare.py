#!/usr/bin/env python
"""PaddleOCR vs 百度OCR 最终对比 — 从 Excel 文件下载图片

数据源: E:\20250601SN码照片以及百度OCR识别结果.xlsx (9,756条)
URL格式: /myapi/admin/api/download?type=download&filePath=... (无需登录态!)
"""
import os, sys, re, json, time, random
from datetime import datetime
import pandas as pd
import requests
import warnings
warnings.filterwarnings('ignore')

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

# === 配置 ===
EXCEL_FILE = r'E:\20250601SN码照片以及百度OCR识别结果.xlsx'
SAMPLE_SIZE = 20
DOWNLOAD_DIR = r'C:\Users\209548\.workbuddy\skills\css-paddleocr-sn\final_test_images'
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

SN_PATTERN = re.compile(r'\d{20,30}')
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0',
    'Referer': 'https://css.vanward.com/',
    'Accept': 'image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8',
}

# ====================================================================
def load_samples(n=50):
    print(f"[1/4] 加载 Excel ({n} 随机样本)...")
    df = pd.read_excel(EXCEL_FILE)
    df = df.dropna(subset=['SN码照片', 'ocr识别Sn码'])
    df = df.sample(n=min(n, len(df)), random_state=42)
    print(f"  总数据: {len(pd.read_excel(EXCEL_FILE))} 条, 采样: {len(df)} 条")
    return df

# ====================================================================
def download_image(url, idx):
    local = os.path.join(DOWNLOAD_DIR, f'sample_{idx:03d}.jpg')
    try:
        r = requests.get(url, headers=HEADERS, timeout=30, verify=False)
        if r.status_code == 200 and 'image' in r.headers.get('Content-Type', ''):
            with open(local, 'wb') as f:
                f.write(r.content)
            return local
    except:
        pass
    return None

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
def main():
    print("=" * 70)
    print("  PaddleOCR vs 百度OCR 批量对比（Excel 数据源）")
    print("=" * 70)
    
    # [1] 加载
    df = load_samples(SAMPLE_SIZE)
    
    # [2] 初始化 PaddleOCR
    print(f"\n[2/4] 初始化 PaddleOCR (en)...")
    ocr = PaddleOCR(lang='en')
    print("  初始化完成")
    
    # [3] 下载 + 识别
    print(f"\n[3/4] 下载图片 + PaddleOCR 识别...")
    results = []
    dl_ok, dl_fail, ocr_fail = 0, 0, 0
    total_time = 0
    
    for i, (_, row) in enumerate(df.iterrows()):
        print(f"\n--- {i+1}/{len(df)} 工单: {row['关联工单编号']} ---")
        
        # 下载
        local = download_image(row['SN码照片'], i+1)
        if not local:
            print(f"  [FAIL] 下载失败")
            dl_fail += 1
            continue
        dl_ok += 1
        
        # PaddleOCR
        try:
            t0 = time.time()
            r = ocr.predict(local)[0]
            elapsed = time.time() - t0
            total_time += elapsed
            
            texts = r.get('rec_texts', [])
            scores = r.get('rec_scores', [])
            sn, conf = extract_sn(texts, scores)
            
            baidu_ocr = str(row['ocr识别Sn码']).strip()
            
            p_vs_baidu = (sn == baidu_ocr) if sn else False
            sn_same = (sn == baidu_ocr)
            
            print(f"  百度OCR: {baidu_ocr}")
            print(f"  PaddleOCR: {sn or 'N/A'} ({conf:.1%})")
            print(f"  匹配: {'✓' if p_vs_baidu else '✗'}")
            print(f"  耗时: {elapsed:.1f}s | 文本: {' | '.join(texts[:3])}")
            
            results.append({
                'idx': i+1, 'order_id': row['关联工单编号'],
                'baidu_ocr': baidu_ocr, 'paddle_sn': sn,
                'confidence': round(conf, 4), 'match': p_vs_baidu,
                'time': round(elapsed, 2),
                'all_texts': ' | '.join(texts[:5])
            })
            
        except Exception as e:
            print(f"  [FAIL] OCR失败: {str(e)[:80]}")
            ocr_fail += 1
    
    # [4] 统计
    print("\n" + "=" * 70)
    print("  [4/4] 统计结果")
    print("=" * 70)
    
    n = len(results)
    if n == 0:
        print(f"\n  [FAIL] 无成功样本! 下载成功:{dl_ok} 失败:{dl_fail} OCR失败:{ocr_fail}")
        return
    
    match_count = sum(1 for r in results if r['match'])
    avg_t = total_time / n
    match_rate = match_count / n * 100
    
    print(f"\n  样本统计:")
    print(f"    总采样: {len(df)}, 下载成功: {dl_ok}, 下载失败: {dl_fail}")
    print(f"    识别成功: {n}, OCR失败: {ocr_fail}")
    print(f"    平均耗时: {avg_t:.1f}s/张")
    print(f"")
    print(f"  ┌────────────────────────────────┬───────┬─────────┐")
    print(f"  │ 指标                           │ 匹配数 │ 匹配率  │")
    print(f"  ├────────────────────────────────┼───────┼─────────┤")
    print(f"  │ PaddleOCR vs 百度OCR           │ {match_count:>4}/{n:<4}│ {match_rate:>6.2f}% │")
    print(f"  └────────────────────────────────┴───────┴─────────┘")
    
    # 不匹配分析
    mismatches = [r for r in results if not r['match']]
    if mismatches:
        print(f"\n  不匹配样本详情 ({len(mismatches)}个):")
        for r in mismatches[:10]:
            print(f"    #{r['idx']} 百度={r['baidu_ocr']} Paddle={r['paddle_sn']}")
    
    # 结论
    print(f"\n  === 结论 ===")
    cost_per_year = 50000  # 假设百度OCR年费5万
    if match_rate >= 95:
        print(f"  ✅ PaddleOCR 匹配率 {match_rate:.1f}%，接近百度OCR水平")
        print(f"  ✅ 可考虑用 PaddleOCR 替代百度OCR，每年节省约{','.join(str(cost_per_year))}元")
    elif match_rate >= 85:
        print(f"  ⚠️ PaddleOCR 匹配率 {match_rate:.1f}%，基本可用但需后处理优化")
        print(f"  ⚠️ 建议保留百度OCR为主，PaddleOCR 作为离线备选")
    else:
        print(f"  ❌ PaddleOCR 匹配率 {match_rate:.1f}%，暂不建议替代")
    
    # 保存结果
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # JSON
    out_json = os.path.join(DOWNLOAD_DIR, f'comparison_{ts}.json')
    with open(out_json, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    # Markdown 报告
    out_md = os.path.join(DOWNLOAD_DIR, f'comparison_{ts}.md')
    md = f"""# PaddleOCR vs 百度OCR 对比报告

> 生成: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | 样本: {n} | 数据源: Excel

## 总体结果

| 指标 | 结果 |
|------|------|
| 测试样本 | {n} |
| 匹配数 | {match_count} |
| **匹配率** | **{match_rate:.2f}%** |
| 平均识别时间 | {avg_t:.1f}s/张 |

## 详细数据

| # | 工单编号 | 百度OCR | PaddleOCR | 置信度 | 匹配 | 耗时 |
|---|----------|---------|-----------|--------|:--:|------|
"""
    for r in results:
        md += f"| {r['idx']} | {r['order_id']} | {r['baidu_ocr'][:20]} | {r['paddle_sn'] or 'N/A'} | {r['confidence']:.1%} | {'✓' if r['match'] else '✗'} | {r['time']:.1f}s |\n"
    
    md += f"""
## 结论

{'✅ PaddleOCR 匹配率 {:.1f}%，可考虑替代百度OCR（降本）'.format(match_rate) if match_rate >= 95 else '⚠️ 需优化后再评估'}
"""
    with open(out_md, 'w', encoding='utf-8') as f:
        f.write(md)
    
    print(f"\n  JSON: {out_json}")
    print(f"  报告: {out_md}")
    
    return results

if __name__ == '__main__':
    main()
