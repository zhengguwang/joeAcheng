"""分析 vwll 数据库表分组"""
import pymysql
from collections import defaultdict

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
cursor = conn.cursor(pymysql.cursors.DictCursor)

cursor.execute('''
    SELECT TABLE_NAME, TABLE_COMMENT
    FROM information_schema.TABLES
    WHERE TABLE_SCHEMA = %s AND TABLE_TYPE = %s
    ORDER BY TABLE_NAME
''', ('vwll', 'BASE TABLE'))
all_tables = cursor.fetchall()

# 合并分片表
shards = {}
regular = []
checked = set()
for row in all_tables:
    name = row['TABLE_NAME']
    if name in checked:
        continue
    parts = name.rsplit('_', 1)
    if len(parts) == 2 and parts[1].isdigit() and int(parts[1]) <= 20:
        base = '_'.join(parts[:-1])
        if base not in shards:
            shards[base] = {'count': 0, 'comment': ''}
        shards[base]['count'] += 1
        if row['TABLE_COMMENT']:
            shards[base]['comment'] = row['TABLE_COMMENT']
        checked.add(name)
    else:
        regular.append({'name': name, 'comment': row['TABLE_COMMENT']})

# 打印结果
print('=== 分片表组 ===')
for prefix in sorted(shards.keys()):
    info = shards[prefix]
    nums = []
    for t in all_tables:
        tn = t['TABLE_NAME']
        if tn.startswith(prefix):
            p2 = tn.rsplit('_', 1)
            if len(p2) == 2 and p2[1].isdigit():
                nums.append(int(p2[1]))
    max_num = max(nums) if nums else 0
    print(f'{prefix}_0~{max_num} | {info["count"]}张 | {info["comment"]}')

print()
print(f'=== 普通表 ({len(regular)} 张) ===')
for t in sorted(regular, key=lambda x: x['name']):
    comment = t['comment'] if t['comment'] else ''
    print(f'{t["name"]} | {comment}')

cursor.close()
conn.close()
