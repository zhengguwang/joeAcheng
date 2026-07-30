#!/usr/bin/env python
"""PaddleOCR SN码识别 + 与百度OCR对比"""
import os, sys, re, json, time

# === 环境配置（必须在 import paddleocr 之前） ===
E_CACHE = r'C:\Users\209548\WorkBuddy\2026-06-04-09-38-42\e\workbuddy-paddle\models\.paddlex'
VENV = r'C:\Users\209548\WorkBuddy\2026-06-04-09-38-42\e\workbuddy-paddle\venv\Lib\site-packages'

# ===== 自动加载压缩中间件 (COMPRESS-001) =====
sys.path.insert(0, r'C:\Users\209548\.workbuddy\skills\compression-middleware\scripts')
from middleware import compress_if_needed, get_compressor
compressor = get_compressor()
# ==============================================

os.environ['PADDLE_PDX_CACHE_HOME'] = E_CACHE
os.environ['PADDLE_PDX_ENABLE_MKLDNN_BYDEFAULT'] = '0'  # 修复 oneDNN 推理 bug
sys.path.insert(0, VENV)

from paddleocr import PaddleOCR

# === SN 码提取 ===
SN_PATTERN = re.compile(r'\d{20,30}')

def extract_sn(texts, scores):
    for text, score in zip(texts, scores):
        m = SN_PATTERN.search(text)
        if m and score > 0.8:
            return m.group(), score
    return None, 0

# === 主流程 ===
def main(image_paths, expected_sns=None, baidu_ocrs=None):
    ocr = PaddleOCR(lang='en')
    
    if expected_sns is None:
        expected_sns = [''] * len(image_paths)
    if baidu_ocrs is None:
        baidu_ocrs = [''] * len(image_paths)
    
    results = []
    print("=" * 70)
    print("  PaddleOCR SN Recognition Test")
    print("=" * 70)
    
    for i, img in enumerate(image_paths):
        if not os.path.exists(img):
            print("  SKIP: {} not found".format(img))
            continue
        
        fname = os.path.basename(img)
        expected = expected_sns[i] if i < len(expected_sns) else ''
        baidu = baidu_ocrs[i] if i < len(baidu_ocrs) else ''
        
        print("\n--- {} ---".format(fname))
        print("Expected : {}".format(expected))
        if baidu:
            print("Baidu OCR: {} [MATCH]" if baidu == expected else "Baidu OCR: {} [MISMATCH]", baidu)
        
        start = time.time()
        r = ocr.predict(img)[0]
        elapsed = time.time() - start
        
        texts = r.get('rec_texts', [])
        scores = r.get('rec_scores', [])
        
        sn, conf = extract_sn(texts, scores)
        match_str = "[MATCH]" if sn == expected else "[MISMATCH]" if sn else "[NO SN FOUND]"
        
        print("PaddleOCR: {} {:.1f}% {}".format(sn or 'N/A', conf*100 if sn else 0, match_str))
        print("All texts: {}".format(' | '.join(texts)))
        print("Time: {:.1f}s".format(elapsed))
        
        results.append({
            "image": fname, "expected": expected, "baidu": baidu,
            "paddle_sn": sn, "paddle_conf": float(conf),
            "match": sn == expected, "time": round(elapsed, 1),
        })
    
    return results


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python ocr_compare.py <image1> [image2] ...")
        sys.exit(1)
    
    images = sys.argv[1:]
    main(images)
