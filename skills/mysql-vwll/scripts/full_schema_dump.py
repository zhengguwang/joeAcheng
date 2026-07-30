"""
全面梳理 vwll 数据库所有表的列结构
输出到 CSV 文件
"""
import pymysql
import csv
import os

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
    read_timeout=60,
    cursorclass=pymysql.cursors.DictCursor,
)

cursor = conn.cursor()

# 获取所有表
cursor.execute('''
    SELECT TABLE_NAME, TABLE_COMMENT
    FROM information_schema.TABLES
    WHERE TABLE_SCHEMA = %s AND TABLE_TYPE = %s
    ORDER BY TABLE_NAME
''', ('vwll', 'BASE TABLE'))
tables = cursor.fetchall()

output_dir = r"C:\Users\209548\WorkBuddy\2026-06-15-08-37-41"
output_file = os.path.join(output_dir, "vwll_database_schema.csv")

with open(output_file, 'w', newline='', encoding='utf-8-sig') as f:
    writer = csv.writer(f)
    writer.writerow(['表名', '表注释', '字段名', '字段类型', '主键', '注释', '示例数据(前3条)'])
    
    for idx, table in enumerate(tables):
        table_name = table['TABLE_NAME']
        table_comment = table['TABLE_COMMENT']
        
        print(f"[{idx+1}/{len(tables)}] {table_name}")
        
        # 查询列信息
        cursor.execute('''
            SELECT COLUMN_NAME, DATA_TYPE, COLUMN_KEY, COLUMN_COMMENT, COLUMN_TYPE
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s
            ORDER BY ORDINAL_POSITION
        ''', ('vwll', table_name))
        columns = cursor.fetchall()
        
        for col in columns:
            # 取示例数据
            sample = ""
            try:
                cursor.execute(f"SELECT `{col['COLUMN_NAME']}` FROM `{table_name}` LIMIT 3")
                rows = cursor.fetchall()
                if rows:
                    sample = "; ".join(str(r[col['COLUMN_NAME']])[:50] for r in rows)
            except:
                pass
            
            writer.writerow([
                table_name,
                table_comment,
                col['COLUMN_NAME'],
                col['DATA_TYPE'],
                col['COLUMN_KEY'],
                col['COLUMN_COMMENT'],
                sample
            ])

cursor.close()
conn.close()

print(f"\n[OK] 完成！共 {len(tables)} 张表，CSV 已保存到：{output_file}")
