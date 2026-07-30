"""CSS 售后电商安装单结算明细导出脚本
由 ecommerce-settlement-export Skill 调用。
根据传入的时间范围，从 CSS 数据库导出电商渠道安装单财务结算明细。

调用方式：
    python export_script.py <start_date> <end_date> <output_path>

示例：
    python export_script.py 2025-06-01 2025-06-30 out.xlsx
"""
import sys
sys.stdout.reconfigure(encoding='utf-8')
import pymysql
import pandas as pd
from datetime import datetime

if len(sys.argv) < 4:
    print("用法: python export_script.py <start_date> <end_date> <output_path>")
    print("示例: python export_script.py 2025-06-01 2025-06-30 out.xlsx")
    sys.exit(1)

START_DATE = sys.argv[1]
END_DATE = sys.argv[2]
OUTPUT_PATH = sys.argv[3]

DB_HOST = 'readonly-cluster-l3.mysql.rds.aliyuncs.com'
DB_PORT = 3306
DB_USER = 'dev_readonly'
DB_PWD = 'wBmc6%Ps'

# 7个电商来源（拼音代码）
ECOM_SOURCES = ['jingDongDingDanZhuanDan','tianMaoDingDanZhuanDan','douYinDingDanZhuanDan',
                'suNingDingDanZhuanDan','pinDuoDuoDingDanZhuanDan','o2oZhuanDan','banNiuDingDanZhuanDan']
SOURCES_STR = "','".join(ECOM_SOURCES)

# 35列：SQL表达式 → 中文列名
COLS = [
    ('s.suo_shu_yue_fen', '所属月份'),
    ('s.guan_lian_ye_wu_bian_hao', '关联业务编号'),
    ('s.shi_fu_yong_hu_ming', '师傅用户名'),
    ('s.shi_fu_xing_ming', '师傅姓名'),
    ('s.shi_fu_dian_hua', '师傅电话'),
    ('s.sn_ma', 'SN码'),
    ('s.chan_pin_ming_cheng', '产品名称'),
    ('s.chan_pin_bian_hao', '产品编号'),
    ('s.jie_suan_zhuang_tai', '结算状态'),
    ('s.jie_suan_shi_jian', '结算时间'),
    ('s.gong_dan_fu_wu_fei', '工单服务费'),
    ('s.yuan_cheng_fei', '远程费'),
    ('s.hao_ping_jiang_li_fei', '好评激励费'),
    ('s.kou_fa_fei', '扣罚费'),
    ('s.fei_yong_zong_ji', '费用总计'),
    ('s.ying_jie_fu_wu_fei', '应结服务费'),
    ('s.ying_jie_yuan_cheng_fei', '应结远程费'),
    ('s.ying_jie_fei_yong_zong_ji', '应结费用总计'),
    ('s.jie_suan_biao_qian', '结算标签'),
    ('s.jie_suan_bei_zhu', '结算备注'),
    ('s.shi_fou_yi_chang', '是否异常'),
    ('s.kou_fa_yuan_yin', '扣罚原因'),
    ('s.kao_he_biao_zhun', '考核标准'),
    ('s.cai_wu_kou_fa_jine', '财务扣罚金额'),
    ('s.yi_ji_wang_dian', '一级网点'),
    ('s.fu_wu_zhong_xin', '服务中心'),
    ('s.pin_pai', '品牌'),
    ('s.jie_suan_lei_xing', '结算类型'),
    ('f.shi_fu_wan_gong_shi_jian', '师傅完工时间'),
    ('f.wang_dian_ming_cheng', '网点名称'),
    ('f.gong_dan_lian_xi_dian_hua', '联系电话'),
    ('f.ke_hu_di_zhi', '客户地址'),
    ('f.lian_xi_di_zhisheng', '省'),
    ('f.lian_xi_di_zhishi', '市'),
    ('f.lian_xi_di_zhiqu', '区'),
]

SQL_COLS = ", ".join([c[0] for c in COLS])
CN_COLS = [c[1] for c in COLS]

print(f"⚡ 导出电商安装单结算明细")
print(f"   时间范围: {START_DATE} ~ {END_DATE}")
print(f"   来源: {ECOM_SOURCES}")
print(f"   输出: {OUTPUT_PATH}")
print()

conn = pymysql.connect(host=DB_HOST, port=DB_PORT, user=DB_USER, password=DB_PWD,
                       database='dospaas', charset='utf8mb4', connect_timeout=30)

try:
    sql = f"""
        SELECT {SQL_COLS}
        FROM dos_settlement_cai_wu_jie_suan_ming_xi_history s
        INNER JOIN dos_order_fu_wu_dan_history f ON s.guan_lian_ye_wu_bian_hao = f.case_number
        WHERE s.gong_dan_lai_yuan IN ('{SOURCES_STR}')
          AND s.jie_suan_lei_xing = 'I'
          AND f.shi_fu_wan_gong_shi_jian >= '{START_DATE}'
          AND f.shi_fu_wan_gong_shi_jian < '{END_DATE}'
    """

    print("🔍 执行查询...")
    start = datetime.now()
    
    cur = conn.cursor()
    cur.execute(sql)
    
    all_rows = []
    while True:
        batch = cur.fetchmany(10000)
        if not batch:
            break
        all_rows.extend(batch)
    
    elapsed = (datetime.now() - start).total_seconds()
    print(f"✅ 获取 {len(all_rows):,d} 行, 耗时 {elapsed:.1f}s")
    
    df = pd.DataFrame(all_rows, columns=CN_COLS)
    
    print("💾 写入 Excel...")
    df.to_excel(OUTPUT_PATH, index=False, engine='openpyxl')
    print(f"✅ 导出完成: {OUTPUT_PATH}")
    print(f"   行数: {len(df):,d}, 列数: {len(df.columns)}")

finally:
    conn.close()
