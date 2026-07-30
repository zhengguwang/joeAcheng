# -*- coding: utf-8 -*-
"""
处理零售和工程汇总CSV，模糊匹配相似地址，输出三个带颜色标记的Excel表。
表1: 工程汇总 - 相似地址聚合
表2: 零售汇总 - 相似地址聚合
表3: 工程+零售合并 - 相似地址聚合

判断逻辑: 同一网点的不同工单，如果地址相似(含地址+详细地址)，
产品数量合计>=100台，则标黄色背景。
"""
import csv, os, re
from datetime import datetime
from difflib import SequenceMatcher
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter

OUT = r'C:\Users\209548\WorkBuddy\2026-06-23-09-52-57\output'
LATEST_RETAIL = r'C:\Users\209548\WorkBuddy\2026-06-23-09-52-57\output\零售单汇总_20260623_184430.csv'
LATEST_ENG = r'C:\Users\209548\WorkBuddy\2026-06-23-09-52-57\output\工程单汇总_20260623_184448.csv'

YELLOW_FILL = PatternFill(start_color='FFFF00', end_color='FFFF00', fill_type='solid')
HEADER_FILL = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
HEADER_FONT = Font(color='FFFFFF', bold=True, size=11)
NORMAL_FONT = Font(size=10)
THIN_BORDER = Border(
    left=Side(style='thin'),
    right=Side(style='thin'),
    top=Side(style='thin'),
    bottom=Side(style='thin')
)

def normalize(s):
    """标准化地址文本，去除空行、归一化空白"""
    if not s:
        return ''
    s = str(s).strip()
    s = re.sub(r'\s+', '', s)
    s = s.replace('/', '').replace('\\', '').replace('·', '')
    return s

def get_detail_addr(full_addr):
    """从完整地址中提取详细地址部分（'|'后面的部分）"""
    if '|' in full_addr:
        return normalize(full_addr.split('|', 1)[1])
    return normalize(full_addr)

def addr_sim(a, b):
    """用SequenceMatcher计算两个地址的相似度（较小规模使用）"""
    a_n = get_detail_addr(a)
    b_n = get_detail_addr(b)
    if not a_n or not b_n:
        return 0
    return SequenceMatcher(None, a_n, b_n).ratio()

def cluster_addresses_fast(addresses, threshold=3):
    """快速聚类：用4-gram倒排索引，适合大规模数据"""
    n = len(addresses)
    parent = list(range(n))
    
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    
    def union(x, y):
        px, py = find(x), find(y)
        if px != py:
            parent[px] = py
    
    # 构建4-gram倒排索引
    index = {}
    for i, addr in enumerate(addresses):
        norm = get_detail_addr(addr)
        for j in range(max(0, len(norm) - 3)):
            substr = norm[j:j+4]
            if substr not in index:
                index[substr] = []
            index[substr].append(i)
    
    # 两两聚类：共享≥threshold个不同4-gram就认为是相似地址
    for i in range(n):
        norm = get_detail_addr(addresses[i])
        seen = {}
        for j in range(max(0, len(norm) - 3)):
            substr = norm[j:j+4]
            for other in index.get(substr, []):
                if other != i:
                    seen[other] = seen.get(other, 0) + 1
        for other, count in seen.items():
            if count >= threshold:
                union(i, other)
    
    # 给每个根节点分配 ID
    root_to_cluster = {}
    cluster_id = 0
    result = {}
    for i in range(n):
        r = find(i)
        if r not in root_to_cluster:
            root_to_cluster[r] = cluster_id
            cluster_id += 1
        result[i] = root_to_cluster[r]
    return result

def cluster_addresses_seq(addresses, threshold=0.65):
    """用SequenceMatcher聚类（小规模精确匹配）"""
    n = len(addresses)
    parent = list(range(n))
    
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    
    def union(x, y):
        px, py = find(x), find(y)
        if px != py:
            parent[px] = py
    
    for i in range(n):
        for j in range(i + 1, n):
            sim = addr_sim(addresses[i], addresses[j])
            if sim >= threshold:
                union(i, j)
    
    root_to_cluster = {}
    cluster_id = 0
    result = {}
    for i in range(n):
        r = find(i)
        if r not in root_to_cluster:
            root_to_cluster[r] = cluster_id
            cluster_id += 1
        result[i] = root_to_cluster[r]
    return result

def process_sheet(ws, title, data, header):
    """处理单个sheet: 写入数据、聚合、标记颜色"""
    # 找到关键列的索引
    col_names = {h: i for i, h in enumerate(header)}
    wd_idx = col_names.get('网点名称')
    addr_idx = col_names.get('客户地址')
    detail_idx = col_names.get('详细地址')
    date_idx = col_names.get('安装日期')
    qty_idx = col_names.get('安装数量')
    
    if wd_idx is None or addr_idx is None or qty_idx is None:
        raise ValueError(f'缺少必要列: 当前表头={header}')
    
    # 写表头
    for col_idx, h in enumerate(header, 1):
        cell = ws.cell(row=1, column=col_idx, value=h)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = THIN_BORDER
    
    if not data:
        return
    
    # 按网点分组进行地址聚类
    wd_groups = {}
    for idx, row in enumerate(data):
        wd = str(row[wd_idx]) if len(row) > wd_idx else ''
        full_addr = (str(row[addr_idx]) if len(row) > addr_idx else '') + '|' + (str(row[detail_idx]) if len(row) > detail_idx else '')
        # 解析数量
        qty_str = str(row[qty_idx]) if len(row) > qty_idx else '0'
        try:
            qty = int(float(qty_str))
        except (ValueError, IndexError):
            qty = 0
        if wd not in wd_groups:
            wd_groups[wd] = []
        wd_groups[wd].append((idx, full_addr, qty))
    
    # 对每个网点聚类（记录每个簇的工单数）
    cluster_totals = {}     # (网点, cluster_id) -> total_qty
    cluster_cases = {}      # (网点, cluster_id) -> set(工单编号)
    data_cluster = {}       # 原始索引 -> (网点, cluster_id)
    
    case_idx = col_names.get('工单编号')
    
    for wd, items in wd_groups.items():
        addresses = [item[1] for item in items]
        if len(items) == 1:
            # 单行：自成一簇但不标记（需要至少2个不同工单）
            idx, addr, qty = items[0]
            cid = 0
            data_cluster[idx] = (wd, cid)
            cluster_totals[(wd, cid)] = qty
            cluster_cases[(wd, cid)] = {data[idx][case_idx] if case_idx else ''}
        elif len(items) <= 50:
            # 小规模用精确SequenceMatcher
            cluster_map = cluster_addresses_seq(addresses, threshold=0.65)
            for i, (orig_idx, addr, qty) in enumerate(items):
                cid = cluster_map[i]
                data_cluster[orig_idx] = (wd, cid)
                key = (wd, cid)
                cluster_totals[key] = cluster_totals.get(key, 0) + qty
                if key not in cluster_cases:
                    cluster_cases[key] = set()
                cluster_cases[key].add(data[orig_idx][case_idx] if case_idx else '')
        else:
            # 大规模用4-gram快速聚类
            cluster_map = cluster_addresses_fast(addresses, threshold=3)
            for i, (orig_idx, addr, qty) in enumerate(items):
                cid = cluster_map[i]
                data_cluster[orig_idx] = (wd, cid)
                key = (wd, cid)
                cluster_totals[key] = cluster_totals.get(key, 0) + qty
                if key not in cluster_cases:
                    cluster_cases[key] = set()
                cluster_cases[key].add(data[orig_idx][case_idx] if case_idx else '')
    
    # 标记哪些行需要高亮（合计≥100 且 至少有2个不同工单）
    highlight = {}
    for orig_idx, (wd, cid) in data_cluster.items():
        total = cluster_totals[(wd, cid)]
        case_set = cluster_cases.get((wd, cid), set())
        # 只有当一个聚类中有≥2个不同工单且合计≥100时才标黄
        highlight[orig_idx] = total >= 100 and len(case_set) >= 2
    
    # 排序: 网点名称 → 客户地址 → 详细地址 → 安装日期
    def sort_key(row_data):
        wd = str(row_data[wd_idx]) if len(row_data) > wd_idx else ''
        addr = str(row_data[addr_idx]) if len(row_data) > addr_idx else ''
        detail = str(row_data[detail_idx]) if len(row_data) > detail_idx else ''
        date_str = str(row_data[date_idx]) if len(row_data) > date_idx else ''
        date_start = date_str.split('~')[0].strip() if '~' in date_str else date_str
        return (wd, addr, detail, date_start)
    
    sorted_data = sorted(enumerate(data), key=lambda x: sort_key(x[1]))
    
    # 写数据行
    for row_idx, (orig_idx, row) in enumerate(sorted_data, 2):
        for col_idx in range(len(header)):
            val = row[col_idx] if col_idx < len(row) else ''
            cell = ws.cell(row=row_idx, column=col_idx + 1, value=val)
            cell.font = NORMAL_FONT
            cell.alignment = Alignment(vertical='center', wrap_text=True)
            cell.border = THIN_BORDER
            # 如果该行属于聚合≥100的簇，标黄
            is_hl = highlight.get(orig_idx, False)
            if is_hl:
                cell.fill = YELLOW_FILL
    
    # 自动调整列宽
    for col_idx in range(1, len(header) + 1):
        max_len = len(str(header[col_idx - 1]))
        for row_idx in range(2, len(sorted_data) + 2):
            val = ws.cell(row=row_idx, column=col_idx).value
            if val:
                # 中文字符按2个宽度算
                cell_len = sum(2 if ord(c) > 127 else 1 for c in str(val))
                max_len = max(max_len, min(cell_len, 80))
        ws.column_dimensions[get_column_letter(col_idx)].width = max_len + 2
    
    # 冻结首行
    ws.freeze_panes = 'A2'

def load_csv(path):
    """加载CSV，返回表头和行数据"""
    with open(path, 'r', encoding='utf-8-sig') as f:
        reader = csv.reader(f)
        header = next(reader)
        data = [row for row in reader]
    return header, data

def main():
    print('开始处理...', datetime.now())
    
    # 加载CSV
    eng_header, eng_data = load_csv(LATEST_ENG)
    retail_header, retail_data = load_csv(LATEST_RETAIL)
    print(f'工程汇总: {len(eng_data):,} 行')
    print(f'零售汇总: {len(retail_data):,} 行')
    
    # 统一列名（零售第一列是"网点名称(服务商)"，工程是"网点名称"）
    # 表1: 工程汇总 - 用数据本身的列
    # 表2: 零售汇总 - 用数据本身的列
    # 表3: 合并
    
    # 找出相同的列结构
    # 工程: 网点名称, 工单编号, 客户电话, 客户地址, 详细地址, 安装日期, 安装数量, 应结服务费, 实结服务费
    # 零售: 网点名称(服务商), 工单编号, 客户电话, 客户地址, 详细地址, 安装日期, 安装数量, 应结服务费, 实结服务费
    
    # 统一列索引: 0=网点名称, 1=工单编号, 2=客户电话, 3=客户地址, 4=详细地址, 5=安装日期, 6=安装数量, 7=应结服务费, 8=实结服务费
    # 对零售表，重命名第一列
    
    common_header = ['网点名称', '工单编号', '客户电话', '客户地址', '详细地址', '安装日期', '安装数量', '应结服务费', '实结服务费']
    
    # 标准化零售数据
    retail_std = []
    for row in retail_data:
        # 零售: 0=网点名称(服务商), 1=工单编号, 2=客户电话, 3=客户地址, 4=详细地址, 5=安装日期, 6=安装数量, 7=应结, 8=实结
        retail_std.append(row)
    
    eng_std = eng_data  # 工程格式已一致
    
    wb = Workbook()
    
    # ------ 表1: 工程汇总 ------
    print('\n表1: 工程汇总...')
    ws1 = wb.active
    ws1.title = '工程-相似地址聚合'
    process_sheet(ws1, '工程-相似地址聚合', eng_std, common_header)
    
    # ------ 表2: 零售汇总 ------
    print('表2: 零售汇总...')
    ws2 = wb.create_sheet('零售-相似地址聚合')
    process_sheet(ws2, '零售-相似地址聚合', retail_std, common_header)
    
    # ------ 表3: 合并 ------
    print('表3: 工程+零售合并...')
    ws3 = wb.create_sheet('合并-相似地址聚合')
    # 合并数据，加上来源列
    merged_header = ['来源'] + common_header
    merged_data = []
    for row in eng_std:
        merged_data.append(['工程'] + row)
    for row in retail_std:
        merged_data.append(['零售'] + row)
    print(f'合并数据: {len(merged_data):,} 行')
    process_sheet(ws3, '合并-相似地址聚合', merged_data, merged_header)
    
    # 保存
    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    out_path = os.path.join(OUT, f'相似地址聚合_{ts}.xlsx')
    wb.save(out_path)
    print(f'\n完成! 已保存: {out_path}')
    print(datetime.now())

if __name__ == '__main__':
    main()
