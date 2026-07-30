# -*- coding: utf-8 -*-
"""
故障知识库 — 数据提取脚本
从 CSS 售后数据库提取故障-配件-产品关联数据

用法：
  python extract_knowledge.py                          # 提取全量数据
  python extract_knowledge.py --sample 10000            # 采样提取
  python extract_knowledge.py --month 2026-05           # 按月份提取
  python extract_knowledge.py --output ./data           # 指定输出目录
  python extract_knowledge.py --build-contextual-summaries  # 构建上下文前缀摘要（Contextual Retrieval）

输出：
  - knowledge_base.csv         # 故障知识库主数据
  - product_fault_stats.csv    # 产品-故障统计
  - product_parts_stats.csv    # 产品-配件统计
  - fault_summary.json         # JSON格式汇总（用于快速查询）
"""

import pymysql
import csv
import json
import io
import sys
import os
import argparse
from datetime import datetime
from collections import defaultdict

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# ── 数据库连接 ────────────────────────────────────────────
DB_CONFIG = {
    "host": "readonly-cluster-l3.mysql.rds.aliyuncs.com",
    "port": 3306,
    "user": "dev_readonly",
    "password": "wBmc6%Ps",
    "database": "dospaas",
    "charset": "utf8mb4",
    "connect_timeout": 10,
}

def get_conn():
    return pymysql.connect(**DB_CONFIG)

# ── SQL 查询 ──────────────────────────────────────────────
BASE_SQL = """
SELECT
    p.chan_pin_xing_hao,
    p.chan_pin_ming_cheng,
    p.chan_pin_fen_lei,
    p.chan_pin_pin_lei,
    p.gu_zhang_xian_xiang,
    p.gu_zhang_yuan_yin,
    p.yi_ji_gu_zhang,
    p.er_ji_gu_zhang,
    p.san_ji_gu_zhang,
    p.fu_wu_cuo_shi,
    p.wei_xiu_fang_shi,
    p.wei_xiu_pei_jian,
    p.gu_zhang_lei_bie,
    p.chan_pin_sn_ma,
    p.shi_fu_wan_gong_shi_jian,
    w.pei_jian_bian_hao,
    w.pei_jian_ming_cheng,
    w.pei_jian_xing_hao,
    w.pei_jian_fen_lei,
    w.shi_yong_shu_liang,
    w.pei_jian_dan_jia,
    w.pei_jian_xiao_ji,
    w.he_xiao_zhuang_tai,
    w.pei_jian_bao_nei_wai
FROM dos_order_fu_wu_dan_chan_pin_ming_xi p
LEFT JOIN dos_warehouse_pei_jian_shi_yong_ming_xi w
    ON p.guan_lian_gong_dan_bian_hao = w.guan_lian_gong_dan_bian_hao
WHERE p.shi_fu_wan_gong_shi_jian IS NOT NULL
  AND p.gu_zhang_xian_xiang IS NOT NULL
  AND TRIM(p.gu_zhang_xian_xiang) != ''
"""

def fetch_data(conn, sample=None, month=None):
    """提取数据"""
    sql = BASE_SQL
    if month:
        year, mon = month.split("-")
        sql += f" AND DATE_FORMAT(p.shi_fu_wan_gong_shi_jian, '%Y-%m') = '{month}'"
    sql += " ORDER BY p.shi_fu_wan_gong_shi_jian DESC"
    if sample:
        sql += f" LIMIT {sample}"
    
    print(f"[INFO] 执行查询: {sql[:120]}...")
    with conn.cursor() as cur:
        cur.execute(sql)
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
    print(f"[INFO] 提取 {len(rows)} 条记录")
    return cols, rows

# ── 统计计算 ──────────────────────────────────────────────
def build_stats(cols, rows):
    """构建故障知识统计"""
    # 1. 产品 × 故障现象 → 频次
    product_fault = defaultdict(lambda: defaultdict(int))
    # 2. 产品 × 故障现象 → 配件统计
    product_parts = defaultdict(lambda: defaultdict(lambda: {"count": 0, "total_price": 0.0}))
    # 3. 产品 × 故障现象 → 服务措施统计
    product_measure = defaultdict(lambda: defaultdict(int))
    # 4. 故障现象 → 原因关联
    fault_cause = defaultdict(lambda: defaultdict(int))

    idx = {c: i for i, c in enumerate(cols)}

    for r in rows:
        product = r[idx["chan_pin_xing_hao"]] or ""
        fault = r[idx["gu_zhang_xian_xiang"]] or ""
        cause = r[idx["yi_ji_gu_zhang"]] or ""
        measure = r[idx["fu_wu_cuo_shi"]] or ""
        parts_name = r[idx["pei_jian_ming_cheng"]] or ""
        parts_price = float(r[idx["pei_jian_xiao_ji"]] or 0)

        if not product or not fault:
            continue

        product_fault[product][fault] += 1

        if cause:
            fault_cause[fault][cause] += 1

        if measure:
            product_measure[f"{product}|{fault}"][measure] += 1

        if parts_name:
            key = f"{product}|{fault}"
            product_parts[key][parts_name]["count"] += 1
            product_parts[key][parts_name]["total_price"] += parts_price

    # 转为可排序/可输出结构
    result = {
        "product_fault": {p: dict(fs) for p, fs in product_fault.items()},
        "fault_cause": {f: dict(cs) for f, cs in fault_cause.items()},
        "product_measure": {k: dict(v) for k, v in product_measure.items()},
        "product_parts": {
            k: {pn: {"count": info["count"], "total_price": round(info["total_price"], 2)}
                for pn, info in v.items()}
            for k, v in product_parts.items()
        },
    }
    return result

# ── 输出 ──────────────────────────────────────────────────
def write_csv(cols, rows, output_dir):
    """输出CSV"""
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "knowledge_base.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(cols)
        writer.writerows(rows)
    print(f"[OUTPUT] CSV: {path} ({len(rows)} 行)")

def write_json(stats, output_dir):
    """输出JSON"""
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "fault_summary.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
    print(f"[OUTPUT] JSON: {path}")

def write_stats_csv(stats, output_dir):
    """输出统计CSV"""
    os.makedirs(output_dir, exist_ok=True)
    
    # 产品-故障统计
    path = os.path.join(output_dir, "product_fault_stats.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["产品型号", "故障现象", "出现次数"])
        for prod, faults in stats["product_fault"].items():
            for fault, cnt in sorted(faults.items(), key=lambda x: -x[1])[:20]:
                w.writerow([prod, fault, cnt])
    print(f"[OUTPUT] 产品故障统计: {path}")
    
    # 故障-原因统计
    path = os.path.join(output_dir, "fault_cause_stats.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["故障现象", "故障原因", "出现次数"])
        for fault, causes in stats["fault_cause"].items():
            for cause, cnt in sorted(causes.items(), key=lambda x: -x[1])[:10]:
                w.writerow([fault, cause, cnt])
    print(f"[OUTPUT] 故障原因统计: {path}")

def print_top_stats(stats):
    """打印Top统计"""
    print("\n" + "=" * 60)
    print("故障知识库 Top 统计")
    print("=" * 60)
    
    # Top 产品故障
    print("\n🏆 产品 × 故障 Top 20:")
    items = []
    for prod, faults in stats["product_fault"].items():
        for fault, cnt in faults.items():
            items.append((prod, fault, cnt))
    items.sort(key=lambda x: -x[2])
    for i, (p, f, c) in enumerate(items[:20], 1):
        print(f"  {i:2d}. [{p}] → [{f}] 共 {c} 次")
    
    # Top 故障-配件
    print("\n🏆 故障 × 配件 Top 20:")
    items = []
    for key, parts in stats["product_parts"].items():
        for pn, info in parts.items():
            items.append((key, pn, info["count"], info["total_price"]))
    items.sort(key=lambda x: -x[2])
    for i, (k, pn, cnt, price) in enumerate(items[:20], 1):
        prod, fault = k.split("|")
        print(f"  {i:2d}. [{prod}]{fault} → {pn} (×{cnt}, ¥{price:.2f})")

def query_by_product(stats, product_model, fault_phenomenon=None):
    """根据产品型号查询故障知识"""
    print(f"\n{'='*60}")
    print(f"🔍 查询: 产品={product_model}", end="")
    if fault_phenomenon:
        print(f", 故障={fault_phenomenon}")
    else:
        print()
    print('='*60)

    # 该产品的所有故障
    fault_data = stats["product_fault"].get(product_model, {})
    if not fault_data:
        print("\n  ⚠️ 未找到该产品型号的故障记录")
        return
    
    if fault_phenomenon:
        cnt = fault_data.get(fault_phenomenon, 0)
        if cnt == 0:
            print(f"\n  ⚠️ 未找到该故障现象，该产品已知故障:")
            for f, c in sorted(fault_data.items(), key=lambda x: -x[1])[:10]:
                print(f"    - {f} ({c}次)")
            return
        print(f"\n  📊 出现 {cnt} 次")
        
        # 故障原因
        key = f"{product_model}|{fault_phenomenon}"
        causes = stats["fault_cause"].get(fault_phenomenon, {})
        if causes:
            print(f"\n  📋 故障原因排名:")
            for c, n in sorted(causes.items(), key=lambda x: -x[1])[:5]:
                print(f"    {c} ({n}次, {n/cnt*100:.0f}%)")
        
        # 维修措施
        measures = stats["product_measure"].get(key, {})
        if measures:
            print(f"\n  🔧 维修措施排名:")
            for m, n in sorted(measures.items(), key=lambda x: -x[1])[:5]:
                print(f"    {m} ({n}次, {n/cnt*100:.0f}%)")
        
        # 配件
        parts = stats["product_parts"].get(key, {})
        if parts:
            print(f"\n  📦 常用配件:")
            for pn, info in sorted(parts.items(), key=lambda x: -x[1]["count"], reverse=True)[:10]:
                pct = info["count"] / cnt * 100
                avg_price = info["total_price"] / info["count"] if info["count"] > 0 else 0
                print(f"    {pn} (出现{info['count']}次, {pct:.0f}%, 均价¥{avg_price:.2f})")
        else:
            print(f"\n  📦 常用配件: (无配件使用记录)")
    else:
        print(f"\n  📊 该产品共 {len(fault_data)} 种故障:")
        for f, c in sorted(fault_data.items(), key=lambda x: -x[1])[:20]:
            pct = c / sum(fault_data.values()) * 100
            key = f"{product_model}|{f}"
            parts = stats["product_parts"].get(key, {})
            parts_info = f", 关联{len(parts)}种配件" if parts else ""
            print(f"    - {f} ({c}次, {pct:.1f}%){parts_info}")

# ── 主流程 ────────────────────────────────────────────────
def build_contextual_summaries(output_dir="./data"):
    """
    为知识库记录构建上下文前缀摘要（Contextual Retrieval）。
    
    从原始服务单表 dos_order_fu_wu_dan_chan_pin_ming_xi 读取，
    按产品型号+故障现象聚合后生成前缀摘要。
    输出 contextual_summaries.csv 可作为 BM25 检索的索引。
    """
    print("[INFO] 构建上下文前缀摘要...")
    conn = get_conn()
    
    with conn.cursor() as cur:
        cur.execute("""
            SELECT 
                p.chan_pin_xing_hao,
                ANY_VALUE(p.chan_pin_ming_cheng) as chan_pin_ming_cheng,
                p.gu_zhang_xian_xiang,
                ANY_VALUE(p.yi_ji_gu_zhang) as yi_ji_gu_zhang,
                ANY_VALUE(p.er_ji_gu_zhang) as er_ji_gu_zhang,
                ANY_VALUE(p.fu_wu_cuo_shi) as fu_wu_cuo_shi,
                COUNT(*) as occur_count,
                GROUP_CONCAT(DISTINCT w.pei_jian_ming_cheng SEPARATOR ';') as parts_used
            FROM dos_order_fu_wu_dan_chan_pin_ming_xi p
            LEFT JOIN dos_warehouse_pei_jian_shi_yong_ming_xi w
                ON p.guan_lian_gong_dan_bian_hao = w.guan_lian_gong_dan_bian_hao
            WHERE p.shi_fu_wan_gong_shi_jian IS NOT NULL
              AND p.gu_zhang_xian_xiang IS NOT NULL
              AND TRIM(p.gu_zhang_xian_xiang) != ''
              AND p.chan_pin_xing_hao IS NOT NULL
              AND TRIM(p.chan_pin_xing_hao) != ''
            GROUP BY p.chan_pin_xing_hao, p.gu_zhang_xian_xiang
            ORDER BY occur_count DESC
            LIMIT 5000
        """)
        records = cur.fetchall()
    print(f"  [数据] 读取 {len(records)} 条聚合记录")
    
    summaries = []
    batch_size = 50
    
    for i in range(0, len(records), batch_size):
        batch = records[i:i+batch_size]
        batch_results = []
        
        for r in batch:
            model, name, fault, cause1, cause2, measure, cnt, parts_used = r
            
            # 生成结构化前缀摘要（模板驱动，无需外部LLM调用）
            prefix_parts = []
            prefix_parts.append(f"[节选自 {model}")
            if name:
                prefix_parts.append(f"({name})")
            prefix_parts.append(" 的故障记录] ")
            
            # 核心摘要
            cause = cause1 or cause2 or ""
            summary_parts = []
            summary_parts.append(f"产品型号 {model}")
            if name:
                summary_parts.append(f"({name})")
            if fault:
                summary_parts.append(f"出现故障「{fault}」")
            if cause:
                summary_parts.append(f"原因为「{cause[:30]}」")
            if measure:
                summary_parts.append(f"标准维修措施为「{measure[:50]}」")
            if parts_used:
                summary_parts.append(f"涉及配件：{parts_used[:80]}")
            summary_parts.append(f"共记录 {cnt} 次维修。")
            
            contextual_summary = "".join(prefix_parts) + " ".join(summary_parts)
            
            batch_results.append({
                "id": f"{model}|{fault}",
                "product_model": model,
                "product_name": name,
                "fault_name": fault,
                "contextual_summary": contextual_summary,
                "raw_fault_cause": cause1 or cause2 or "",
                "raw_common_measure": measure,
                "parts_used": parts_used or "",
                "occur_count": cnt,
            })
        
        summaries.extend(batch_results)
        
        if (i // batch_size) % 10 == 0:
            print(f"  [进度] {min(i+batch_size, len(records))}/{len(records)}")
    
    # 输出
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "contextual_summaries.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "product_model", "product_name", "fault_name", "contextual_summary",
                     "raw_fault_cause", "raw_common_measure", "parts_used", "occur_count"])
        for s in summaries:
            w.writerow([s["id"], s["product_model"], s["product_name"],
                        s["fault_name"], s["contextual_summary"], s["raw_fault_cause"],
                        s["raw_common_measure"], s["parts_used"], s["occur_count"]])
    print(f"[OUTPUT] 上下文摘要: {path} ({len(summaries)} 条)")
    
    # 同时输出 JSON（供程序加载）
    path_json = os.path.join(output_dir, "contextual_summaries.json")
    with open(path_json, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=2)
    print(f"[OUTPUT] JSON: {path_json}")
    
    conn.close()
    print("[INFO] 语境摘要构建完成")


def main():
    parser = argparse.ArgumentParser(description="故障知识库数据提取")
    parser.add_argument("--sample", type=int, help="采样条数")
    parser.add_argument("--month", type=str, help="提取月份 (如 2026-05)")
    parser.add_argument("--output", type=str, default="./data", help="输出目录")
    parser.add_argument("--query", type=str, help="查询产品型号")
    parser.add_argument("--fault", type=str, help="查询故障现象（需配合--query）")
    parser.add_argument("--build-contextual-summaries", action="store_true",
                        help="构建上下文前缀摘要")
    args = parser.parse_args()

    if args.build_contextual_summaries:
        build_contextual_summaries(args.output)
        return

    conn = get_conn()
    
    if args.query:
        # 查询模式：只需要统计数据，不需要全部提取
        # 先提取该产品的样本数据
        print(f"[INFO] 查询模式: 产品={args.query}")
        cur = conn.cursor()
        cur.execute("""
            SELECT p.gu_zhang_xian_xiang, p.yi_ji_gu_zhang, p.fu_wu_cuo_shi,
                   w.pei_jian_ming_cheng, w.pei_jian_xiao_ji
            FROM dos_order_fu_wu_dan_chan_pin_ming_xi p
            LEFT JOIN dos_warehouse_pei_jian_shi_yong_ming_xi w
                ON p.guan_lian_gong_dan_bian_hao = w.guan_lian_gong_dan_bian_hao
            WHERE p.shi_fu_wan_gong_shi_jian IS NOT NULL
              AND p.chan_pin_xing_hao = %s
              AND p.gu_zhang_xian_xiang IS NOT NULL
              AND TRIM(p.gu_zhang_xian_xiang) != ''
            LIMIT 1000
        """, (args.query,))
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
        
        if not rows:
            print(f"  未找到产品 {args.query} 的维修记录")
        else:
            stats = build_stats(cols, rows)
            query_by_product(stats, args.query, args.fault)
        
        conn.close()
        return

    # 提取模式
    cols, rows = fetch_data(conn, sample=args.sample, month=args.month)
    if not rows:
        print("[WARN] 无数据可提取")
        conn.close()
        return

    # 输出原始数据
    write_csv(cols, rows, args.output)
    
    # 构建统计
    print("[INFO] 构建统计...")
    stats = build_stats(cols, rows)
    
    # 输出统计
    write_json(stats, args.output)
    write_stats_csv(stats, args.output)
    
    # 打印Top统计
    print_top_stats(stats)
    
    conn.close()
    print("\n[INFO] 完成")

if __name__ == "__main__":
    main()
