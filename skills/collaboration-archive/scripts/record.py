#!/usr/bin/env python3
"""协作档案记录工具 — 通过 notesmd-cli 写入 Obsidian"""

import subprocess
import sys
import json
from datetime import date
from pathlib import Path

NOTESMD = str(Path.home() / ".workbuddy/bin/notesmd-cli.exe")


def create_record(task: str, task_type: str, tags: list[str], detail: str = ""):
    """创建一条新的协作记录（前置记录）"""
    today = date.today().isoformat()
    filename = f"小澄协作/记录/{today}-{short_name(task)}"

    content = f"""---
date: {today}
type: {task_type}
tags: [{', '.join(f'\"{t}\"' for t in tags)}]
status: 进行中
task: '{task}'
output: ''
skills_used: []
duration: ''
value: ''
---

## 背景

{detail}

## 状态

⏳ 进行中 - 待产出
"""

    cmd = [NOTESMD, "create", filename, "--content", content]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"ERROR: {result.stderr}", file=sys.stderr)
        return False
    print(f"CREATED: {filename}")
    return True


def update_record(filename: str, output: str, duration: str = "",
                  value: str = "", skills: list[str] = None):
    """更新已有记录（产出后更新）"""
    cmd_set = [
        (NOTESMD, "frontmatter", "set", filename, "status", "已完成"),
        (NOTESMD, "frontmatter", "set", filename, "output", output),
    ]
    if duration:
        cmd_set.append((NOTESMD, "frontmatter", "set", filename, "duration", duration))
    if value:
        cmd_set.append((NOTESMD, "frontmatter", "set", filename, "value", value))
    if skills:
        cmd_set.append((NOTESMD, "frontmatter", "set", filename, "skills_used",
                       json.dumps(skills, ensure_ascii=False)))

    for cmd in cmd_set:
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"ERROR updating {filename}: {result.stderr}", file=sys.stderr)
            return False

    # Append to note body
    append_cmd = [
        NOTESMD, "frontmatter", "get", filename
    ]
    # We'll use a simple append approach
    print(f"UPDATED: {filename}")
    return True


def short_name(task: str, max_chars: int = 10) -> str:
    """从任务描述中提取短文件名"""
    # Remove quotes, take first N chars
    name = task.replace("'", "").replace('"', "").strip()
    if len(name) > max_chars:
        name = name[:max_chars]
    # Remove problematic characters
    import re
    name = re.sub(r'[\\/:*?"<>|]', '', name)
    return name


def list_records(limit: int = 20):
    """列出最近的协作记录"""
    cmd = [NOTESMD, "list", "小澄协作/记录"]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"ERROR: {result.stderr}", file=sys.stderr)
        return
    print(result.stdout)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: record.py create <task> <type> [tags_json] [detail]")
        print("       record.py update <filename> <output> [duration] [value] [skills_json]")
        print("       record.py list")
        sys.exit(1)

    action = sys.argv[1]
    if action == "create" and len(sys.argv) >= 4:
        tags = json.loads(sys.argv[4]) if len(sys.argv) > 4 else []
        detail = sys.argv[5] if len(sys.argv) > 5 else ""
        create_record(sys.argv[2], sys.argv[3], tags, detail)
    elif action == "update" and len(sys.argv) >= 4:
        skills = json.loads(sys.argv[6]) if len(sys.argv) > 6 else None
        update_record(sys.argv[2], sys.argv[3],
                       sys.argv[4] if len(sys.argv) > 4 else "",
                       sys.argv[5] if len(sys.argv) > 5 else "",
                       skills)
    elif action == "list":
        list_records()
    else:
        print("Invalid arguments")
        sys.exit(1)
