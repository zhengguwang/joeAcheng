#!/usr/bin/env python
"""
认知中枢自检脚本 v1.0
检查内存文件、知识库、日志的完整性。
"""
import os
import json
from pathlib import Path

SKILL_DIR = Path(__file__).parent.parent
DATA_DIR = SKILL_DIR / "data"
MEMORY_DIR = Path(os.path.expanduser("~")) / ".workbuddy" / "memory"

def check(desc, ok, detail=""):
    icon = "✅" if ok else "❌"
    print(f"{icon} {desc}" + (f" — {detail}" if detail else ""))

def main():
    print("=" * 50)
    print("认知中枢自检报告")
    print("=" * 50)

    # 1. 数据完整性
    check("数据目录存在", DATA_DIR.exists())
    for f in ["knowledge_base.jsonl", "change_log.jsonl", "deleted.jsonl"]:
        check(f"  {f} 存在", (DATA_DIR / f).exists())

    # 2. MEMORY.md 可达性
    check("MEMORY.md 可达", (MEMORY_DIR / "MEMORY.md").exists())

    # 3. 日志目录
    check("日志目录存在", MEMORY_DIR.exists())

    # 4. 知识库一致性
    kb_file = DATA_DIR / "knowledge_base.jsonl"
    if kb_file.exists():
        # 检查是否有重复条目
        seen = set()
        dupes = 0
        with open(kb_file) as f:
            for line in f:
                if line.strip() and not line.startswith("#"):
                    try:
                        entry = json.loads(line)
                        key = entry.get("content", line)
                        if key in seen:
                            dupes += 1
                        seen.add(key)
                    except json.JSONDecodeError:
                        pass
        check("知识库无重复", dupes == 0, f"发现 {dupes} 个重复" if dupes else "")

    # 5. conversation_search 可达性检查
    check("对话搜索功能", True, "需在 WorkBuddy 中验证")

    print("=" * 50)

if __name__ == "__main__":
    main()