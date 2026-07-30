#!/usr/bin/env python3
"""
认知中枢 备份/恢复工具

Usage:
    python backup.py backup                    # 创建备份
    python backup.py restore <backup-file>     # 恢复备份
    python backup.py list                      # 列出所有备份
"""

import json
import os
import sys
import shutil
import datetime
from pathlib import Path
import zipfile

# ===== 自动加载压缩中间件 (COMPRESS-001) =====
sys.path.insert(0, r'C:\Users\209548\.workbuddy\skills\compression-middleware\scripts')
from middleware import compress_if_needed, get_compressor
compressor = get_compressor()
# ==============================================

# Windows GBK fix
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

SKILL_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = SKILL_DIR / "data"
WORKBUDDY_DIR = Path.home() / ".workbuddy"
BACKUP_DIR = WORKBUDDY_DIR / "backups"


def do_backup():
    """创建备份"""
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_name = f"cognitive-backup-{timestamp}.zip"
    backup_path = BACKUP_DIR / backup_name

    with zipfile.ZipFile(backup_path, "w", zipfile.ZIP_DEFLATED) as zf:
        # 备份 data/ 目录
        if DATA_DIR.exists():
            for f in DATA_DIR.rglob("*"):
                if f.is_file():
                    arcname = str(f.relative_to(SKILL_DIR))
                    zf.write(f, arcname)
        
        # 备份 MEMORY.md
        memory_md = WORKBUDDY_DIR / "memory" / "MEMORY.md"
        if memory_md.exists():
            zf.write(memory_md, "backup_context/MEMORY.md")
        
        # 写入元信息
        meta = {
            "tool": "cognitive-core-backup",
            "version": "1.0",
            "created_at": timestamp,
            "files": [str(f) for f in DATA_DIR.rglob("*") if f.is_file()]
        }
        zf.writestr("backup_meta.json", json.dumps(meta, ensure_ascii=False, indent=2))

    size = os.path.getsize(backup_path)
    print(f"✅ 备份完成: {backup_path} ({size / 1024:.1f} KB)")
    return str(backup_path)


def do_restore(backup_file: str):
    """从备份恢复"""
    backup_path = Path(backup_file)
    if not backup_path.exists():
        print(f"❌ 备份文件不存在: {backup_file}")
        return False

    with zipfile.ZipFile(backup_path, "r") as zf:
        for name in zf.namelist():
            if name.startswith("cognitive-core/") or name == "backup_meta.json" or name.startswith("backup_context/"):
                continue
            # 解压回 data/ 目录
            target = SKILL_DIR / name
            target.parent.mkdir(parents=True, exist_ok=True)
            with open(target, "wb") as f:
                f.write(zf.read(name))
        
        # 恢复 MEMORY.md
        if "backup_context/MEMORY.md" in zf.namelist():
            memory_md = WORKBUDDY_DIR / "memory" / "MEMORY.md"
            memory_md.parent.mkdir(parents=True, exist_ok=True)
            with open(memory_md, "wb") as f:
                f.write(zf.read("backup_context/MEMORY.md"))

    print(f"✅ 恢复完成: {backup_file}")
    return True


def list_backups():
    """列出所有备份"""
    if not BACKUP_DIR.exists():
        print("没有找到备份文件")
        return

    backups = sorted(BACKUP_DIR.glob("cognitive-backup-*.zip"), key=os.path.getmtime, reverse=True)
    if not backups:
        print("没有找到备份文件")
        return

    print(f"共 {len(backups)} 个备份:")
    print("-" * 60)
    for b in backups:
        mtime = datetime.datetime.fromtimestamp(os.path.getmtime(b))
        size = os.path.getsize(b)
        age_days = (datetime.datetime.now() - mtime).days
        print(f"  {b.name}")
        print(f"    时间: {mtime.strftime('%Y-%m-%d %H:%M:%S')} | 大小: {size / 1024:.1f} KB | {age_days} 天前")
    print("-" * 60)


def main():
    if len(sys.argv) < 2:
        print("用法: python backup.py <backup|restore|list> [参数]")
        sys.exit(1)

    command = sys.argv[1]
    
    if command == "backup":
        do_backup()
    elif command == "restore":
        if len(sys.argv) < 3:
            print("用法: python backup.py restore <备份文件路径>")
            sys.exit(1)
        do_restore(sys.argv[2])
    elif command == "list":
        list_backups()
    else:
        print(f"未知命令: {command}")
        sys.exit(1)


if __name__ == "__main__":
    main()
