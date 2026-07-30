#!/usr/bin/env python
"""使用本地图片测试 PaddleOCR 准确率"""
import os, sys, re, time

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

# === SN 码提取 ===
SN_PATTERN = re.compile(r'\d{20,30}')

def extract_sn(texts, scores):
    """从 OCR 结果中提取 20-30 位数字的 SN 码"""
    for text, score in zip(texts, scores):
        m = SN_PATTERN.search(text)
        if m and score > 0.8:
            return m.group(), score
    return None, 0

def main():
    """测试本地图片"""
    print("初始化 PaddleOCR...")
    ocr = PaddleOCR(lang='ch')
    
    # 测试图片目录
    test_dir = r'C:\Users\209548\.workbuddy\skills\css-paddleocr-sn\temp_images'
    
    if not os.path.exists(test_dir):
        print(f"目录不存在：{test_dir}")
        return
    
    # 获取所有图片
    images = [f for f in os.listdir(test_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    
    if not images:
        print(f"目录中没有图片：{test_dir}")
        return
    
    print(f"\n发现 {len(images)} 张图片")
    print("=" * 70)
    
    results = []
    time_sum = 0
    
    for img_name in images:
        img_path = os.path.join(test_dir, img_name)
        
        print(f"\n--- {img_name} ---")
        
        try:
            start = time.time()
            r = ocr.predict(img_path)[0]
            elapsed = time.time() - start
            time_sum += elapsed
            
            texts = r.get('rec_texts', [])
            scores = r.get('rec_scores', [])
            
            sn, conf = extract_sn(texts, scores)
            
            print(f"识别 SN: {sn or 'N/A'} ({conf:.1%} 置信度)")
            print(f"全量文本：{' | '.join(texts)}")
            print(f"识别耗时：{elapsed:.2f}秒")
            
            results.append({
                'image': img_name,
                'sn': sn,
                'confidence': float(conf),
                'texts': texts,
                'time': round(elapsed, 2)
            })
            
        except Exception as e:
            print(f"识别失败：{str(e)}")
    
    # 统计
    print("\n" + "=" * 70)
    print("  统计结果")
    print("=" * 70)
    
    n = len(results)
    if n > 0:
        avg_time = time_sum / n
        print(f"\n测试图片数：{n}")
        print(f"平均识别时间：{avg_time:.2f}秒")
        
        # 统计成功识别的
        success = sum(1 for r in results if r['sn'])
        print(f"成功识别：{success}/{n} ({success/n*100:.2f}%)")
    
    return results

if __name__ == "__main__":
    main()
