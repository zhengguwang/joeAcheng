#!/usr/bin/env python3
"""CSS CRG 图状态检查：遍历 repo 输出构建状态、节点/边数。"""
import os, json, sqlite3

REPOS = [
    ("css-cloud-api", "Java Spring Boot",
     r"C:/Users/209548/WorkBuddy/2026-06-29-14-01-22/css-repos/css-cloud-api"),
    ("css-web", "Vue",
     r"C:/Users/209548/WorkBuddy/2026-06-29-14-01-22/css-repos/css-web"),
    ("css-service-hall", "UniApp",
     r"C:/Users/209548/WorkBuddy/2026-06-29-14-01-22/css-repos/css-service-hall"),
    ("css-app", "UniApp",
     r"C:/Users/209548/WorkBuddy/2026-06-29-14-01-22/css-repos/css-app"),
]

def fmt_size(path):
    size = os.path.getsize(path) if os.path.isfile(path) else 0
    return f"{size/1e9:.1f} GB" if size > 1e9 else f"{size/1e6:.1f} MB"

def main():
    results = []
    for name, rtype, rpath in REPOS:
        gdir = os.path.join(rpath, ".code-review-graph")
        db = os.path.join(gdir, "graph.db")
        gdir_exists = os.path.isdir(gdir)
        db_exists = os.path.isfile(db)
        has_git = os.path.isdir(os.path.join(rpath, ".git"))
        info = {
            "repo": name, "type": rtype,
            "has_git": has_git,
            "graph_built": db_exists,
            "db_size": fmt_size(db) if db_exists else "-",
        }
        if db_exists:
            try:
                con = sqlite3.connect(db); cur = con.cursor()
                cur.execute("SELECT COUNT(*) FROM nodes"); info["nodes"] = cur.fetchone()[0]
                cur.execute("SELECT COUNT(*) FROM edges"); info["edges"] = cur.fetchone()[0]
                cur.execute("SELECT kind, COUNT(*) FROM edges GROUP BY kind ORDER BY 2 DESC");
                info["edge_kinds"] = dict(cur.fetchall())
                con.close()
            except Exception as e:
                info["error"] = str(e)
        results.append(info)
    print(json.dumps(results, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
