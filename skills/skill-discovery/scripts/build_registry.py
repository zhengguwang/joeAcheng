#!/usr/bin/env python3
"""
SKILL_REGISTRY.json 构建脚本（简化版）
扫描 ~/.workbuddy/skills/ 下所有 SKILL.md，生成技能注册索引
"""

# ===== 自动加载压缩中间件 (COMPRESS-001) =====
# import sys
# sys.path.insert(0, r'C:\Users\209548\.workbuddy\skills\compression-middleware\scripts')
# from middleware import compress_if_needed, get_compressor
# compressor = get_compressor()
# ==============================================

import json
import re
from datetime import datetime
from pathlib import Path

SKILLS_BASE = Path.home() / ".workbuddy" / "skills"
REGISTRY_PATH = SKILLS_BASE / "SKILL_REGISTRY.json"


def parse_frontmatter(text: str) -> dict:
    """简单解析 YAML frontmatter（--- 包裹部分）"""
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
    if not m:
        return {}
    result = {}
    lines = m.group(1).split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        if ":" not in line:
            i += 1
            continue
        key, _, val = line.partition(":")
        key = key.strip()
        val = val.strip()
        # 列表：[a, b] 或下行的 - a
        if val.startswith("["):
            try:
                result[key] = json.loads(val)
            except Exception:
                # 手动解析
                inner = val.strip("[]")
                result[key] = [x.strip().strip("'\"") for x in inner.split(",") if x.strip()]
        elif i + 1 < len(lines) and lines[i + 1].strip().startswith("- "):
            lst = []
            while i + 1 < len(lines) and lines[i + 1].strip().startswith("- "):
                i += 1
                item = lines[i].strip()[2:].strip().strip("'\"")
                lst.append(item)
            result[key] = lst
        else:
            result[key] = val.strip("'\"")
        i += 1
    return result


def get_domain(skill_path: Path) -> str:
    rel = skill_path.relative_to(SKILLS_BASE)
    parts = rel.parts
    if len(parts) >= 2:
        return parts[0]
    return "unknown"


def scan_one(skill_path: Path) -> dict | None:
    try:
        text = skill_path.read_text(encoding="utf-8")
    except Exception as e:
        print(f"  [WARN] 无法读取 {skill_path.name}: {e}", file=sys.stderr)
        return None

    fm = parse_frontmatter(text)
    name = fm.get("name", "")
    if not name:
        # 从头文件标题提取
        m2 = re.search(r"^#\s+(.+)$", text, re.MULTILINE)
        if m2:
            name = m2.group(1).strip()
    if not name:
        print(f"  [WARN] {skill_path} 缺少 name，跳过", file=sys.stderr)
        return None

    trigger_words = fm.get("trigger_words", []) or []
    # 尝试从正文提取 trigger_words
    if not trigger_words:
        m3 = re.search(r"trigger_words\s*:\s*\n((?:- .+\n)+)", text)
        if m3:
            trigger_words = [x.strip()[2:].strip().strip("'\"") for x in m3.group(1).split("\n") if x.strip()]

    return {
        "name": name,
        "path": str(skill_path),
        "description": (fm.get("description", "") or "")[:200],
        "trigger_words": trigger_words,
        "domain": get_domain(skill_path),
        "last_used": fm.get("last_used", "") or "",
    }


def build():
    print(f"[INFO] 扫描 {SKILLS_BASE} ...")
    skills = []
    scanned = 0
    for skill_path in SKILLS_BASE.rglob("SKILL.md"):
        scanned += 1
        entry = scan_one(skill_path)
        if entry:
            skills.append(entry)
            print(f"  [OK] {entry['name']} ({entry['domain']})")
        else:
            print(f"  [SKIP] {skill_path}", file=sys.stderr)

    registry = {
        "version": "1.0",
        "last_scan": datetime.now().isoformat(timespec="seconds"),
        "skills": skills,
    }
    print(f"\n[INFO] 扫描完成：{scanned} 个文件，成功 {len(skills)} 个")
    return registry


def save(registry: dict):
    REGISTRY_PATH.write_text(
        json.dumps(registry, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )
    print(f"[INFO] 索引已保存：{REGISTRY_PATH}（{len(registry['skills'])} 个 Skill）")


def main():
    if not SKILLS_BASE.exists():
        print(f"[ERROR] 目录不存在：{SKILLS_BASE}", file=sys.stderr)
        sys.exit(1)

    registry = build()
    save(registry)


if __name__ == "__main__":
    main()
