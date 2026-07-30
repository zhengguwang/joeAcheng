# -*- coding: utf-8 -*-
"""
语境前缀构建脚本 — Cognitive Core Contextual Retrieval 支持

为 knowledge_base.jsonl 中的每条知识条目生成上下文前缀摘要，
提升 conversation_search 的检索命中率。

基于 ai-agent-book 第 3 章 Contextual Retrieval 模式：
分块前 LLM 生成前缀摘要 → 失败率降 49~67%

用法：
  python build_contextual_prefixes.py                           # 全量构建
  python build_contextual_prefixes.py --incremental             # 增量（仅处理无前缀的条目）
  python build_contextual_prefixes.py --stats                   # 仅统计
"""

import json
import os
import sys
import argparse
from datetime import datetime

# ── 配置 ──────────────────────────────────────────────────
# knowledge_base.jsonl 路径
KNOWLEDGE_BASE_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "knowledge_base.jsonl")
CONTEXTUAL_PREFIXES_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "contextual_prefixes.jsonl")
ADVANCED_CARDS_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "advanced_cards.jsonl")


def load_knowledge_base(path):
    """加载 knowledge_base.jsonl"""
    if not os.path.exists(path):
        print(f"[WARN] 文件不存在: {path}")
        return []
    entries = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#'):
                entries.append(json.loads(line))
    print(f"[LOAD] 知识库: {len(entries)} 条")
    return entries


def load_existing_prefixes(path):
    """加载已存在的语境前缀"""
    if not os.path.exists(path):
        return {}
    prefixes = {}
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                entry = json.loads(line)
                prefixes[entry.get("key", "")] = entry
    print(f"[LOAD] 已有前缀: {len(prefixes)} 条")
    return prefixes


def generate_contextual_prefix(entry):
    """
    为单条知识生成上下文前缀摘要。
    
    目前使用模板驱动生成（无需 LLM 调用）。
    如需更高精度，可改为 LLM 生成：
      prompt = f"为以下知识生成一段 30 字以内的上下文前缀摘要：{entry['content']}"
    """
    content = entry.get("content", "")
    category = entry.get("category", "general")
    timestamp = entry.get("timestamp", "")
    source = entry.get("source", "用户告知")
    
    # 从 content 中提取核心
    content_preview = content[:60] if len(content) > 60 else content
    
    # 按 category 定制前缀模板
    prefix_templates = {
        "user_profile": f"[关于用户个人信息的记录，源自{source}，{timestamp}] {content_preview}",
        "project_rule": f"[关于项目规则的决策记录，源自{source}，{timestamp}] {content_preview}",
        "reference": f"[关于参考信息的笔记，源自{source}，{timestamp}] {content_preview}",
        "decision": f"[关于业务决策的记录，源自{source}，{timestamp}] {content_preview}",
    }
    
    prefix = prefix_templates.get(category, 
        f"[关于{category}的信息，源自{source}，{timestamp}] {content_preview}")
    
    return {
        "key": entry.get("key", f"auto_{int(datetime.now().timestamp())}"),
        "category": category,
        "contextual_prefix": prefix,
        "original_content": content,
        "built_at": datetime.now().isoformat(),
    }


def build_all_prefixes(kb_entries, existing=None, incremental=False):
    """构建所有语境前缀"""
    if existing is None:
        existing = {}
    
    results = []
    stats = {"new": 0, "existing_kept": 0, "skipped": 0}
    
    for entry in kb_entries:
        key = entry.get("key", "")
        
        if incremental and key in existing:
            # 增量模式：已有前缀的跳过
            results.append(existing[key])
            stats["existing_kept"] += 1
            continue
        
        prefix_entry = generate_contextual_prefix(entry)
        
        if key:
            prefix_entry["key"] = key
            results.append(prefix_entry)
            stats["new"] += 1
        else:
            stats["skipped"] += 1
    
    # 追加已有但不在当前知识库中的前缀（保留历史）
    if incremental:
        for key, val in existing.items():
            if key not in {e.get("key", "") for e in results}:
                results.append(val)
                stats["existing_kept"] += 1
    
    return results, stats


def save_prefixes(prefixes, path):
    """保存语境前缀"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for p in prefixes:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    print(f"[OUTPUT] 语境前缀: {path} ({len(prefixes)} 条)")


def print_stats(prefixes, kb_count):
    """打印统计"""
    print(f"\n{'='*50}")
    print("📊 语境前缀统计")
    print(f"{'='*50}")
    
    categories = {}
    for p in prefixes:
        cat = p.get("category", "unknown")
        categories[cat] = categories.get(cat, 0) + 1
    
    print(f"\n总知识条目: {kb_count}")
    print(f"有前缀条目: {len(prefixes)} ({len(prefixes)/max(kb_count,1)*100:.1f}%)")
    print(f"\n分类分布:")
    for cat, cnt in sorted(categories.items(), key=lambda x: -x[1]):
        print(f"  {cat}: {cnt} 条")
    
    # L1 候选识别：高频查询的条目应升级到 Advanced JSON Cards
    print(f"\nL1 常驻候选（可考虑升级到 advanced_cards.jsonl）:")
    print(f"  当前 {len(prefixes)} 条均为 L2 按需检索")
    print(f"  高频命中（累积查询次数≥3）会自动升级到 L1")


def build_advanced_cards_sample():
    """生成 Advanced JSON Cards 示例数据"""
    sample_cards = [
        {
            "category": "user_profile",
            "subcategory": "role",
            "backstory": "Boss 是万和 CSS 售后产品负责人，同时管理 WorkBuddy 生态",
            "person": "Boss",
            "relationship": "助手-用户",
            "timestamp": datetime.now().isoformat(),
            "key": "boss_role",
            "value": "CSS售后产品负责人，WorkBuddy生态管理者",
            "priority": "high",
        }
    ]
    
    os.makedirs(os.path.dirname(ADVANCED_CARDS_PATH), exist_ok=True)
    with open(ADVANCED_CARDS_PATH, "w", encoding="utf-8") as f:
        for card in sample_cards:
            f.write(json.dumps(card, ensure_ascii=False) + "\n")
    print(f"[OUTPUT] Advanced JSON Cards 示例: {ADVANCED_CARDS_PATH}")
    return sample_cards


# ── 主流程 ────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="语境前缀构建工具")
    parser.add_argument("--incremental", action="store_true", help="增量模式")
    parser.add_argument("--stats", action="store_true", help="仅统计不构建")
    parser.add_argument("--init-cards", action="store_true", help="初始化 Advanced JSON Cards")
    args = parser.parse_args()
    
    # 加载知识库
    kb = load_knowledge_base(KNOWLEDGE_BASE_PATH)
    if not kb:
        print("[WARN] 知识库为空，跳过语境前缀构建")
        if args.init_cards:
            build_advanced_cards_sample()
        return
    
    if args.stats:
        existing = load_existing_prefixes(CONTEXTUAL_PREFIXES_PATH)
        print_stats(list(existing.values()), len(kb))
        return
    
    # 构建语境前缀
    existing_prefixes = load_existing_prefixes(CONTEXTUAL_PREFIXES_PATH)
    prefixes, stats = build_all_prefixes(kb, existing_prefixes, incremental=args.incremental)
    
    save_prefixes(prefixes, CONTEXTUAL_PREFIXES_PATH)
    
    print(f"\n[统计] 新增: {stats['new']}, 保留: {stats['existing_kept']}, 跳过: {stats['skipped']}")
    print_stats(prefixes, len(kb))
    
    # 初始化 L1 Advanced JSON Cards
    if args.init_cards:
        build_advanced_cards_sample()
    
    print("\n[INFO] 完成")


if __name__ == "__main__":
    main()
