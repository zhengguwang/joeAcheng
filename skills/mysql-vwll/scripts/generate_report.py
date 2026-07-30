"""
从 CSV 生成 vwll 数据库中文结构报告
"""

# ===== 自动加载压缩中间件 (COMPRESS-001) =====
import sys
sys.path.insert(0, r'C:\Users\209548\.workbuddy\skills\compression-middleware\scripts')
from middleware import compress_if_needed, get_compressor
compressor = get_compressor()
# ==============================================

import csv

input_file = r"C:\Users\209548\WorkBuddy\2026-06-15-08-37-41\vwll_database_schema.csv"
output_file = r"C:\Users\209548\WorkBuddy\2026-06-15-08-37-41\vwll_database_full_schema.md"

# 按表分组
tables = {}
with open(input_file, 'r', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
    for row in reader:
        tn = row['表名']
        if tn not in tables:
            tables[tn] = {
                'comment': row['表注释'],
                'columns': []
            }
        tables[tn]['columns'].append({
            'name': row['字段名'],
            'type': row['字段类型'],
            'key': row['主键'],
            'comment': row['注释'],
            'sample': row['示例数据(前3条)']
        })

# 按前缀分桶
from collections import defaultdict
prefix_groups = defaultdict(list)
for tn, info in sorted(tables.items()):
    parts = tn.rsplit('_', 1)
    if len(parts) == 2 and parts[1].isdigit():
        base = '_'.join(parts[:-1])
        if base not in prefix_groups:
            prefix_groups[base] = {'shards': [], 'comment': info['comment']}
        prefix_groups[base]['shards'].append({'name': tn, 'comment': info['comment'], 'columns': info['columns']})
    else:
        prefix_groups[tn] = {'shards': [{'name': tn, 'comment': info['comment'], 'columns': info['columns']}] if not info['comment'] else [], 'comment': info['comment'], 'regular': True}

# 重新分组
shard_groups = {}
regular_tables = {}
for tn, info in tables.items():
    parts = tn.rsplit('_', 1)
    if len(parts) == 2 and parts[1].isdigit() and int(parts[1]) <= 20:
        base = '_'.join(parts[:-1])
        if base not in shard_groups:
            shard_groups[base] = {'count': 0, 'comment': '', 'sample_cols': []}
        shard_groups[base]['count'] += 1
        if not shard_groups[base]['comment'] and info['comment']:
            shard_groups[base]['comment'] = info['comment']
        # 取第一张分片的字段作为示例
        if not shard_groups[base]['sample_cols'] and info['columns']:
            shard_groups[base]['sample_cols'] = info['columns'][:10]
    else:
        regular_tables[tn] = {'comment': info['comment'], 'columns': info['columns']}

# 生成报告
lines = []
lines.append("# VWLL 数据库完整结构文档\n")
lines.append("> 条码履历平台生产环境 | MySQL 5.7.44 | 256 张表 | 2026-06-15\n")
lines.append("\n---\n\n")

# 第一部分：表分组总览
lines.append("## 一、表分组总览\n")
lines.append("| 模块 | 前缀 | 表数 | 说明 |\n|------|------|------|------|\n")

# 核心模块
modules = {
    'as_': ('综合服务', 80),      # 安装、活动、服务
    'mes_': ('MES 产品履历', 100), # 产品全生命周期
    'rep_': ('报修/售后', 50),      # 报修订单、SN 生命周期
    'wms_': ('仓储物流', 20),      # 出入库
    'bc_': ('条码/物流', 15),      # 条码、物流订单
    'cms_': ('渠道管理', 35),      # 经销商、渠道
    'cmsplat_': ('平台扫码', 3),
    'ccs_': ('CCS 扫码', 1),
    'plm_': ('PLM', 1),
    'hyx_': ('协同', 1),
    'buyer_': ('买家异常', 1),
    'u9_': ('U9', 1),
    'test_': ('测试', 5),
}

for prefix, (name, est_count) in modules.items():
    if prefix in shard_groups:
        count = shard_groups[prefix]['count']
        comment = shard_groups[prefix]['comment'] or ''
        lines.append(f"| {name} | {prefix}_* | {count} | {comment} |")
    elif prefix == 'test_':
        count = len([t for t in regular_tables if t.startswith('test')])
        lines.append(f"| 测试表 | test_* | {count} | 测试用表 |")
    else:
        count = len([t for t in regular_tables if t.startswith(prefix.strip('_'))])
        if count > 0:
            lines.append(f"| {name} | {prefix}* | {count} | - |")

lines.append("\n---\n\n")

# 第二部分：分片表详解
lines.append("## 二、分片表详解\n")
lines.append("以下表采用 `_0` ~ `_9` 分片设计，查询时需 UNION ALL 跨表。\n")

for prefix in sorted(shard_groups.keys()):
    info = shard_groups[prefix]
    lines.append(f"### {prefix}_* ({info['count']} 张分片)\n")
    if info['comment']:
        lines.append(f"**说明：** {info['comment']}\n")
    
    if info['sample_cols']:
        lines.append("| 字段名 | 类型 | 主键 | 注释 |\n|--------|------|------|------|\n")
        for col in info['sample_cols']:
            key = col['key'].upper() if col['key'] else ''
            lines.append(f"| {col['name']} | {col['type']} | {key} | {col['comment']} |\n")
    lines.append("")

lines.append("---\n\n")

# 第三部分：普通表详解
lines.append("## 三、普通表详解\n")
lines.append(f"共 {len(regular_tables)} 张普通表。\n")

# 按前缀分组打印
regular_by_prefix = defaultdict(list)
for tn, info in regular_tables.items():
    parts = tn.split('_', 1)
    prefix = parts[0] if len(parts) > 1 else 'other'
    regular_by_prefix[prefix].append({'name': tn, 'comment': info['comment'], 'columns': info['columns']})

for prefix in sorted(regular_by_prefix.keys()):
    tbls = regular_by_prefix[prefix]
    lines.append(f"### {prefix}_* 系列 ({len(tbls)} 张)\n")
    for tbl in sorted(tbls, key=lambda x: x['name']):
        lines.append(f"#### {tbl['name']}")
        if tbl['comment']:
            lines.append(f" — {tbl['comment']}\n")
        else:
            lines.append("\n")
        lines.append("| 字段名 | 类型 | 主键 | 注释 |\n|--------|------|------|------|\n")
        for col in tbl['columns']:
            key = col['key'].upper() if col['key'] else ''
            lines.append(f"| {col['name']} | {col['type']} | {key} | {col['comment']} |\n")
        lines.append("")

with open(output_file, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))

print(f"[OK] 报告已生成：{output_file}")
print(f"总表数：{len(tables)}")
print(f"分片表组：{len(shard_groups)}")
print(f"普通表：{len(regular_tables)}")
