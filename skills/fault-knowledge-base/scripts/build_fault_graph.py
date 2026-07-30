# -*- coding: utf-8 -*-
"""
故障知识图谱构建脚本 — 知识图谱检索支持

从 dos_fault_knowledge + dos_fault_knowledge_parts 构建实体-关系三元组，
支持故障知识的多跳路径查询（产品→故障→原因→措施→配件）。

GraphRAG 模式说明：
- 不引入外部图数据库，基于 MySQL 的 GROUP BY + JOIN + LIKE 实现路径遍历
- 基于 ai-agent-book 第 3 章 GraphRAG + 第 8 章知识提取模式

用法：
  python build_fault_graph.py --rebuild           # 完整重建图谱
  python build_fault_graph.py --incremental       # 增量更新
  python build_fault_graph.py --query "JSQ27"     # 查询产品路线
"""

import pymysql
import json
import csv
import os
import sys
import argparse
from datetime import datetime
from collections import defaultdict

sys.stdout = open(sys.stdout.fileno(), mode='w', encoding='utf-8', buffering=1)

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
    conn = pymysql.connect(**DB_CONFIG)
    with conn.cursor() as cur:
        cur.execute("SET SESSION sql_mode = ''")
    return conn


# ── 实体定义 ──────────────────────────────────────────────
ENTITY_TYPES = {
    "product": "产品型号",
    "fault": "故障现象",
    "cause": "故障原因",
    "measure": "维修措施",
    "part": "配件",
}

RELATION_TYPES = {
    "表现": "产品→故障",
    "源于": "故障→原因",
    "措施": "原因→维修措施",
    "使用": "维修措施→配件",
    "关联": "配件→配件（共现）",
}


# ── 构建图谱数据 ──────────────────────────────────────────
def build_entity_relation_triples(conn):
    """从原始服务单表构建实体-关系三元组"""
    print("[INFO] 构建实体-关系三元组（原始源表 → 图谱）...")

    # —— 实体提取 ——
    # 产品实体
    with conn.cursor() as cur:
        cur.execute("""
            SELECT chan_pin_xing_hao,
                   ANY_VALUE(chan_pin_ming_cheng) as chan_pin_ming_cheng,
                   ANY_VALUE(chan_pin_fen_lei) as chan_pin_fen_lei,
                   COUNT(*) as cnt
            FROM dos_order_fu_wu_dan_chan_pin_ming_xi
            WHERE chan_pin_xing_hao IS NOT NULL AND TRIM(chan_pin_xing_hao) != ''
              AND shi_fu_wan_gong_shi_jian IS NOT NULL
            GROUP BY chan_pin_xing_hao
            ORDER BY cnt DESC
        """)
        products = [{"id": r[0], "name": r[1] or "", "category": r[2] or "", "count": r[3]} 
                    for r in cur.fetchall()]
    print(f"  [实体] 产品: {len(products)}")

    # 故障实体
    with conn.cursor() as cur:
        cur.execute("""
            SELECT gu_zhang_xian_xiang, COUNT(*) as cnt
            FROM dos_order_fu_wu_dan_chan_pin_ming_xi
            WHERE gu_zhang_xian_xiang IS NOT NULL AND TRIM(gu_zhang_xian_xiang) != ''
              AND shi_fu_wan_gong_shi_jian IS NOT NULL
            GROUP BY gu_zhang_xian_xiang
            ORDER BY cnt DESC
        """)
        faults = [{"id": r[0], "count": r[1]} for r in cur.fetchall()]
    print(f"  [实体] 故障: {len(faults)}")

    # —— 关系提取 ——
    # 关系1: 产品 → 故障（表现）
    with conn.cursor() as cur:
        cur.execute("""
            SELECT chan_pin_xing_hao, gu_zhang_xian_xiang, COUNT(*) as cnt
            FROM dos_order_fu_wu_dan_chan_pin_ming_xi
            WHERE chan_pin_xing_hao IS NOT NULL AND TRIM(chan_pin_xing_hao) != ''
              AND gu_zhang_xian_xiang IS NOT NULL AND TRIM(gu_zhang_xian_xiang) != ''
              AND shi_fu_wan_gong_shi_jian IS NOT NULL
            GROUP BY chan_pin_xing_hao, gu_zhang_xian_xiang
            ORDER BY cnt DESC
            LIMIT 10000
        """)
        product_fault = [{"source": r[0], "target": r[1], "weight": r[2]} for r in cur.fetchall()]
    print(f"  [关系] 产品→故障: {len(product_fault)}")

    # 关系2: 故障 → 原因 + 关系3: 原因 → 措施
    with conn.cursor() as cur:
        cur.execute("""
            SELECT gu_zhang_xian_xiang, yi_ji_gu_zhang, fu_wu_cuo_shi, COUNT(*) as cnt
            FROM dos_order_fu_wu_dan_chan_pin_ming_xi
            WHERE gu_zhang_xian_xiang IS NOT NULL AND TRIM(gu_zhang_xian_xiang) != ''
              AND yi_ji_gu_zhang IS NOT NULL AND TRIM(yi_ji_gu_zhang) != ''
              AND fu_wu_cuo_shi IS NOT NULL AND TRIM(fu_wu_cuo_shi) != ''
              AND shi_fu_wan_gong_shi_jian IS NOT NULL
            GROUP BY gu_zhang_xian_xiang, yi_ji_gu_zhang, fu_wu_cuo_shi
            ORDER BY cnt DESC
            LIMIT 10000
        """)
        raw = cur.fetchall()
        fault_cause_measure = []
        for row in raw:
            fault_cause_measure.append({"fault": row[0], "cause": row[1], "measure": row[2], "weight": row[3]})
    print(f"  [关系] 故障→原因→措施: {len(fault_cause_measure)}")

    # 关系4: 措施 → 配件
    with conn.cursor() as cur:
        cur.execute("""
            SELECT p.fu_wu_cuo_shi, 
                   ANY_VALUE(w.pei_jian_ming_cheng) as pei_jian_ming_cheng,
                   ANY_VALUE(w.pei_jian_xing_hao) as pei_jian_xing_hao,
                   ANY_VALUE(w.pei_jian_bian_hao) as pei_jian_bian_hao,
                   COUNT(*) as cnt
            FROM dos_order_fu_wu_dan_chan_pin_ming_xi p
            INNER JOIN dos_warehouse_pei_jian_shi_yong_ming_xi w
                ON p.guan_lian_gong_dan_bian_hao = w.guan_lian_gong_dan_bian_hao
            WHERE p.shi_fu_wan_gong_shi_jian IS NOT NULL
              AND p.fu_wu_cuo_shi IS NOT NULL AND TRIM(p.fu_wu_cuo_shi) != ''
              AND w.pei_jian_ming_cheng IS NOT NULL
            GROUP BY p.fu_wu_cuo_shi, w.pei_jian_ming_cheng
            ORDER BY cnt DESC
            LIMIT 10000
        """)
        raw = cur.fetchall()
        measure_part = []
        for row in raw:
            measure_part.append({
                "source": row[0], "target": row[1],
                "target_detail": {"型号": row[2] or "", "编码": row[3] or ""},
                "weight": row[4]
            })
    print(f"  [关系] 措施→配件: {len(measure_part)}")

    graph_data = {
        "entities": {
            "products": products,
            "faults": faults,
        },
        "relations": {
            "product_fault": product_fault,
            "fault_cause_measure": fault_cause_measure,
            "measure_part": measure_part,
        },
        "built_at": datetime.now().isoformat(),
        "statistics": {
            "total_products": len(products),
            "total_faults": len(faults),
            "total_product_fault_relations": len(product_fault),
            "total_fault_cause_measure_relations": len(fault_cause_measure),
            "total_measure_part_relations": len(measure_part),
        }
    }
    return graph_data


def save_graph_data(graph_data, output_dir):
    """保存图谱数据到 JSON + CSV"""
    os.makedirs(output_dir, exist_ok=True)

    # JSON 主数据
    path = os.path.join(output_dir, "fault_knowledge_graph.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(graph_data, f, ensure_ascii=False, indent=2)
    print(f"[OUTPUT] 图谱JSON: {path}")

    # CSV: 产品→故障→配件路径表（方便 SQL 查询）
    path_csv = os.path.join(output_dir, "graph_paths.csv")
    with open(path_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["产品型号", "故障现象", "故障原因", "维修措施", "配件名称", "配件型号", "配件编码", "权重"])
        for pf in graph_data["relations"]["product_fault"]:
            product = pf["source"]
            fault = pf["target"]
            pf_weight = pf["weight"]
            # 找对应的 cause→measure
            matched = [r for r in graph_data["relations"]["fault_cause_measure"]
                       if r["fault"] == fault]
            for m in matched:
                cause = m["cause"]
                measure = m["measure"]
                # 找对应的 measure→part
                parts = [r for r in graph_data["relations"]["measure_part"]
                         if r["source"] == measure]
                if parts:
                    for p in parts:
                        w.writerow([product, fault, cause, measure,
                                    p["target"], p["target_detail"]["型号"],
                                    p["target_detail"]["编码"],
                                    pf_weight * p["weight"]])
                else:
                    w.writerow([product, fault, cause, measure, "", "", "", pf_weight])
    print(f"[OUTPUT] 路径CSV: {path_csv}")


# ── 查询 ──────────────────────────────────────────────────
def graph_query(conn, product_keyword):
    """基于 SQL 的图路径查询"""
    print(f"\n{'='*60}")
    print(f"🔍 图路径检索: 产品关键词={product_keyword}")
    print(f"{'='*60}")

    with conn.cursor() as cur:
        # 路径1: 产品→故障→配件（原始源表 JOIN 查询）
        cur.execute("""
            SELECT 
                p.chan_pin_xing_hao,
                p.gu_zhang_xian_xiang,
                ANY_VALUE(p.yi_ji_gu_zhang) as yi_ji_gu_zhang,
                ANY_VALUE(p.fu_wu_cuo_shi) as fu_wu_cuo_shi,
                ANY_VALUE(w.pei_jian_ming_cheng) as pei_jian_ming_cheng,
                ANY_VALUE(w.pei_jian_xing_hao) as pei_jian_xing_hao,
                ANY_VALUE(w.pei_jian_bian_hao) as pei_jian_bian_hao,
                COUNT(*) as fault_freq,
                COUNT(DISTINCT w.pei_jian_ming_cheng) as part_count
            FROM dos_order_fu_wu_dan_chan_pin_ming_xi p
            LEFT JOIN dos_warehouse_pei_jian_shi_yong_ming_xi w
                ON p.guan_lian_gong_dan_bian_hao = w.guan_lian_gong_dan_bian_hao
            WHERE p.shi_fu_wan_gong_shi_jian IS NOT NULL
              AND p.chan_pin_xing_hao LIKE %s
              AND p.gu_zhang_xian_xiang IS NOT NULL
            GROUP BY p.chan_pin_xing_hao, p.gu_zhang_xian_xiang
            ORDER BY fault_freq DESC
            LIMIT 20
        """, (f"%{product_keyword}%",))
        rows = cur.fetchall()

        if not rows:
            print("\n  ⚠️ 未找到匹配记录")
            return

        print(f"\n  📊 找到 {len(rows)} 条路径记录")
        print(f"\n  🔗 图路径展示:")
        current_product = None
        for r in rows:
            product, fault, cause, measure, part_name, part_model, part_code, freq = r[:8]
            if product != current_product:
                print(f"\n  ┌─ [{product}] (故障频次: {freq})")
                current_product = product
            # 构造图路径缩进
            print(f"  │  ├─ {fault}")
            if cause:
                print(f"  │  │  └─ 原因: {cause[:30]}")
            if measure:
                print(f"  │  │     └─ 措施: {measure[:40]}")
            if part_name:
                print(f"  │  │           └─ 配件: {part_name} ({part_model or ''})")
        print(f"  └──")

    # 路径2: 跨产品同类故障（发现共性规律）
    print(f"\n  📋 跨产品同类故障分析:")
    with conn.cursor() as cur:
        cur.execute("""
            SELECT 
                p2.gu_zhang_xian_xiang,
                COUNT(DISTINCT p2.chan_pin_xing_hao) as product_count,
                COUNT(*) as total_occur
            FROM dos_order_fu_wu_dan_chan_pin_ming_xi p
            JOIN dos_order_fu_wu_dan_chan_pin_ming_xi p2 
                ON p.gu_zhang_xian_xiang = p2.gu_zhang_xian_xiang
                AND p2.chan_pin_xing_hao != p.chan_pin_xing_hao
            WHERE p.shi_fu_wan_gong_shi_jian IS NOT NULL
              AND p2.shi_fu_wan_gong_shi_jian IS NOT NULL
              AND p.chan_pin_xing_hao LIKE %s
              AND p.gu_zhang_xian_xiang IS NOT NULL
              AND TRIM(p.gu_zhang_xian_xiang) != ''
              AND p2.gu_zhang_xian_xiang IS NOT NULL
            GROUP BY p2.gu_zhang_xian_xiang
            HAVING product_count >= 2
            ORDER BY total_occur DESC
            LIMIT 10
        """, (f"%{product_keyword}%",))
        cross = cur.fetchall()
        if cross:
            for r in cross:
                print(f"    - [{r[0]}] 覆盖 {r[1]} 个产品型号，共 {r[2]} 次")
        else:
            print(f"    (无跨产品共现故障)")


# ── 主流程 ────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="故障知识图谱构建工具")
    parser.add_argument("--rebuild", action="store_true", help="完整重建图谱")
    parser.add_argument("--incremental", action="store_true", help="增量更新")
    parser.add_argument("--output", type=str, default="./data/graph", help="输出目录")
    parser.add_argument("--query", type=str, help="查询产品关键词")
    args = parser.parse_args()

    conn = get_conn()

    if args.query:
        graph_query(conn, args.query)
        conn.close()
        return

    if args.rebuild or args.incremental:
        graph_data = build_entity_relation_triples(conn)
        save_graph_data(graph_data, args.output)

        print(f"\n{'='*60}")
        print("📊 图谱统计")
        for k, v in graph_data["statistics"].items():
            print(f"  {k}: {v}")
        print(f"{'='*60}\n")

    conn.close()
    print("[INFO] 完成")


if __name__ == "__main__":
    main()
