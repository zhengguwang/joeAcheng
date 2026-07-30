"""
VWLL 数据库连接测试脚本
用法: python test_connection.py
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from db import get_conn, list_tables, describe_table, exec_query, exec_query_one

# ===== 自动加载压缩中间件 (COMPRESS-001) =====
import sys
sys.path.insert(0, r'C:\Users\209548\.workbuddy\skills\compression-middleware\scripts')
from middleware import compress_if_needed, get_compressor
compressor = get_compressor()
# ==============================================


def main():
    print("=" * 60)
    print("VWLL 数据库连接测试")
    print("=" * 60)

    try:
        conn = get_conn()
        print("[OK] 连接成功")

        # 测试查询
        row = exec_query_one(conn, "SELECT VERSION() AS version")
        print(f"[OK] MySQL 版本: {row['version']}")

        # 列表
        tables = list_tables(conn)
        print(f"[OK] 表数量: {len(tables)}")
        print()

        # 按前缀分组
        prefixes = {}
        for t in tables:
            parts = t['table_name'].rsplit('_', 1)
            if len(parts) == 2 and parts[1].isdigit():
                # 分片表
                base = '_'.join(parts[:-1])
                if base not in prefixes:
                    prefixes[base] = 0
                prefixes[base] += 1
            else:
                base = t['table_name']
                if base not in prefixes:
                    prefixes[base] = 0
                prefixes[base] += 1

        # 打印分片表组
        print("--- 分片表组 ---")
        for prefix, count in sorted(prefixes.items()):
            if count > 1:
                print(f"  {prefix}_0~{count-1} ({count} 张)")

        # 打印普通表（前10个）
        regular = [p for p, c in prefixes.items() if c == 1]
        print(f"\n--- 普通表 ({len(regular)} 张) ---")
        for t in sorted(regular)[:10]:
            print(f"  {t}")
        if len(regular) > 10:
            print(f"  ... 还有 {len(regular)-10} 张")

        conn.close()
        print(f"\n[OK] 测试完成，共 {len(tables)} 张表")

    except Exception as e:
        print(f"[FAIL] {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
