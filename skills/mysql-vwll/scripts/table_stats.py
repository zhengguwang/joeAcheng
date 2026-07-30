"""查询核心表数据量"""
import pymysql

# ===== 自动加载压缩中间件 (COMPRESS-001) =====
import sys
sys.path.insert(0, r'C:\Users\209548\.workbuddy\skills\compression-middleware\scripts')
from middleware import compress_if_needed, get_compressor
compressor = get_compressor()
# ==============================================

conn = pymysql.connect(
    host='rm-wz9dn7f4xk4viuj39oo.mysql.rds.aliyuncs.com',
    port=3306,
    user='chengjunjie',
    password='tZ3q6l27V#',
    database='vwll',
    charset='utf8mb4',
    connect_timeout=10,
    read_timeout=30,
)

cursor = conn.cursor()

tables = [
    'rep_composite_order_0',
    'as_install_finish_0',
    'as_v_i_service_jhp_0',
    'as_activity_info_0',
    'mes_product_activation_infor_0',
    'rep_sn_0',
    'mes_productor_sn_detial',
]

for t in tables:
    try:
        cursor.execute(f'SELECT COUNT(*) FROM `{t}`')
        count = cursor.fetchone()[0]
        print(f'{t:40s} {count:>15,} 行')
    except Exception as e:
        print(f'{t:40s} ERROR: {e}')

# rep_composite_order_0 关键字段统计
print()
print('=== rep_composite_order_0 关键字段统计 ===')
cursor.execute('SELECT COUNT(DISTINCT cms_sales_area) FROM rep_composite_order_0 WHERE cms_sales_area IS NOT NULL')
print(f'销售区域去重数: {cursor.fetchone()[0]}')

cursor.execute('SELECT COUNT(DISTINCT as_doc_no) FROM rep_composite_order_0 WHERE as_doc_no IS NOT NULL')
print(f'安装单号去重数: {cursor.fetchone()[0]}')

cursor.execute('SELECT COUNT(DISTINCT mes_sn) FROM rep_composite_order_0 WHERE mes_sn IS NOT NULL')
print(f'SN 码去重数: {cursor.fetchone()[0]}')

cursor.execute('SELECT COUNT(DISTINCT as_technical_code) FROM rep_composite_order_0 WHERE as_technical_code IS NOT NULL')
print(f'安装师傅工号去重数: {cursor.fetchone()[0]}')

cursor.execute('SELECT COUNT(DISTINCT cms_buyer_name) FROM rep_composite_order_0 WHERE cms_buyer_name IS NOT NULL')
print(f'经销商去重数: {cursor.fetchone()[0]}')

cursor.close()
conn.close()
