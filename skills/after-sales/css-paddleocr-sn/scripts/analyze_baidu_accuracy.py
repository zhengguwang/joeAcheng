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


"""分析百度 OCR 准确率（无需下载图片，直接统计数据库）"""
import pymysql, json
import os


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
import sys
sys.path.insert(0, r'C:\Users\209548\.workbuddy\skills\compression-middleware\scripts')
from middleware import compress_if_needed, get_compressor
compressor = get_compressor()
# ==============================================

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

# === 主流程 ===
def main(sample_size=1000):
    """分析指定时间范围内的 OCR 准确率"""
    conn = pymysql.connect(**DB_CONFIG)
    
    print("\n" + "=" * 70)
    print("  百度 OCR 准确率分析（基于数据库统计）")
    print("=" * 70)
    
    # 查询最近 7 天的数据
    cursor = conn.cursor()
    sql = """
    SELECT 
        COUNT(*) as total,
        SUM(CASE WHEN chan_pin_sn_ma = ocr_sn THEN 1 ELSE 0 END) as exact_match,
        SUM(CASE WHEN chan_pin_sn_ma IS NOT NULL AND ocr_sn IS NOT NULL THEN 1 ELSE 0 END) as valid_data
    FROM dos_order_fu_wu_dan_chan_pin_ming_xi
    WHERE fu_wu_jie_guo = 'wanChengFuWu'
      AND input_time >= DATE_SUB(NOW(), INTERVAL 7 DAY)
      AND chan_pin_sn_ma IS NOT NULL
      AND ocr_sn IS NOT NULL
    """
    cursor.execute(sql)
    result = cursor.fetchone()
    total = result[0] if result[0] else 0
    exact_match = result[1] if result[1] else 0
    valid_data = result[2] if result[2] else 0
    
    print(f"\n【整体统计（最近 7 天）】")
    print(f"  有效样本数：{valid_data}")
    print(f"  完全匹配：{exact_match}")
    print(f"  匹配率：{exact_match/valid_data*100:.2f}%" if valid_data > 0 else "  无有效数据")
    
    # 抽样分析
    if valid_data >= sample_size:
        print(f"\n【抽样分析（{sample_size} 样本）】")
        
        cursor.execute("""
        SELECT 
            chan_pin_sn_ma as system_sn,
            ocr_sn as baidu_ocr
        FROM dos_order_fu_wu_dan_chan_pin_ming_xi
        WHERE fu_wu_jie_guo = 'wanChengFuWu'
          AND input_time >= DATE_SUB(NOW(), INTERVAL 7 DAY)
          AND chan_pin_sn_ma IS NOT NULL
          AND ocr_sn IS NOT NULL
        ORDER BY RAND()
        LIMIT %s
        """, (sample_size,))
        
        samples = cursor.fetchall()
        
        match_count = 0
        mismatch_details = []
        
        for system_sn, baidu_ocr in samples[:sample_size]:
            if system_sn == baidu_ocr:
                match_count += 1
            else:
                # 记录不匹配的详细信息
                if len(mismatch_details) < 20:
                    mismatch_details.append({
                        'system_sn': system_sn,
                        'baidu_ocr': baidu_ocr,
                        'diff_type': get_mismatch_type(system_sn, baidu_ocr)
                    })
        
        rate = match_count / len(samples) * 100 if samples else 0
        
        print(f"\n  抽样数量：{len(samples)}")
        print(f"  完全匹配：{match_count}")
        print(f"  匹配率：{rate:.2f}%")
        
        if mismatch_details:
            print(f"\n【不匹配案例分析（前 20 个）】")
            mismatch_types = {}
            for item in mismatch_details:
                t = item['diff_type']
                mismatch_types[t] = mismatch_types.get(t, 0) + 1
            
            print(f"\n  不匹配类型统计:")
            for t, count in sorted(mismatch_types.items(), key=lambda x: -x[1]):
                print(f"    {t}: {count} 个")
            
            print(f"\n  详细示例:")
            for i, item in enumerate(mismatch_details[:10], 1):
                print(f"\n  示例 {i}:")
                print(f"    系统 SN: {item['system_sn']}")
                print(f"    百度 OCR: {item['baidu_ocr']}")
                print(f"    差异类型：{item['diff_type']}")
    
    # 按天统计
    print(f"\n【按天统计（最近 7 天）】")
    cursor.execute("""
    SELECT 
        DATE(input_time) as day,
        COUNT(*) as total,
        SUM(CASE WHEN chan_pin_sn_ma = ocr_sn THEN 1 ELSE 0 END) as as_m,
        ROUND(SUM(CASE WHEN chan_pin_sn_ma = ocr_sn THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as rate
    FROM dos_order_fu_wu_dan_chan_pin_ming_xi
    WHERE fu_wu_jie_guo = 'wanChengFuWu'
      AND input_time >= DATE_SUB(NOW(), INTERVAL 7 DAY)
      AND chan_pin_sn_ma IS NOT NULL
      AND ocr_sn IS NOT NULL
    GROUP BY DATE(input_time)
    ORDER BY day DESC
    """)
    
    daily_stats = cursor.fetchall()
    print(f"\n  日期          样本数   匹配数   匹配率")
    print(f"  {'-'*45}")
    for row in daily_stats:
        print(f"  {str(row[0])[:10]}  {row[1]:>6}  {row[2]:>6}  {row[3]:>6}%")
    
    conn.close()
    
    return {
        'total': total,
        'exact_match': exact_match,
        'valid_data': valid_data,
        'overall_rate': exact_match/valid_data*100 if valid_data > 0 else 0
    }

def get_mismatch_type(system_sn, baidu_ocr):
    """判断不匹配类型"""
    if not system_sn or not baidu_ocr:
        return "空值"
    
    # 完全一致
    if system_sn == baidu_ocr:
        return "完全一致"
    
    # 包含关系
    if system_sn in baidu_ocr:
        return "系统 SN 包含在百度结果中"
    if baidu_ocr in system_sn:
        return "百度结果包含在系统 SN 中"
    
    # 长度差异
    if len(baidu_ocr) > len(system_sn) + 5:
        return "百度结果有多余字符"
    if len(baidu_ocr) < len(system_sn) - 5:
        return "百度结果缺失字符"
    
    # 相似字符
    if len(system_sn) == len(baidu_ocr):
        diff_count = sum(1 for a, b in zip(system_sn, baidu_ocr) if a != b)
        if diff_count <= 2:
            return "相似字符（1-2 位差异）"
    
    return "其他差异"

if __name__ == "__main__":
    result = main(sample_size=1000)
    
    print("\n" + "=" * 70)
    print(f"总体匹配率：{result['overall_rate']:.2f}% ({result['exact_match']}/{result['valid_data']})")
    print("=" * 70)
