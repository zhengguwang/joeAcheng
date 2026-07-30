#!/usr/bin/env python3
"""CSS CRG 爆炸半径：接受类名或文件路径，自动解析后跑 impact。"""
import subprocess, sys, os, json, sqlite3, re

VENV_PY = r"C:/Users/209548/.workbuddy/binaries/python/envs/default/Scripts/python.exe"
CRG_MOD = "code_review_graph"
REPOS = [
    ("css-cloud-api", r"C:/Users/209548/WorkBuddy/2026-06-29-14-01-22/css-repos/css-cloud-api"),
    ("css-web", r"C:/Users/209548/WorkBuddy/2026-06-29-14-01-22/css-repos/css-web"),
    ("css-service-hall", r"C:/Users/209548/WorkBuddy/2026-06-29-14-01-22/css-repos/css-service-hall"),
    ("css-app", r"C:/Users/209548/WorkBuddy/2026-06-29-14-01-22/css-repos/css-app"),
]

def resolve_class_to_path(class_name):
    """Search all CRG graph.db nodes tables for the class and return (repo_name, file_path)."""
    for name, rpath in REPOS:
        db = os.path.join(rpath, ".code-review-graph", "graph.db")
        if not os.path.isfile(db):
            continue
        try:
            con = sqlite3.connect(db); cur = con.cursor()
            # Search by name (class name) or qualified_name (partial match)
            cur.execute(
                "SELECT file_path, kind FROM nodes WHERE name = ? OR qualified_name LIKE ? LIMIT 5",
                (class_name, f"%{class_name}%")
            )
            rows = cur.fetchall()
            con.close()
            if rows:
                # Prefer class nodes, filter files
                for fp, kind in rows:
                    if kind == "Class":
                        return name, fp
                # Fallback to first match
                return name, rows[0][0]
        except Exception:
            continue
    return None, None

def run_impact(file_path, depth, repo_path):
    """Run impact --files <path> --depth <N>."""
    try:
        result = subprocess.run(
            [VENV_PY, "-m", CRG_MOD, "impact", "--files", file_path, "--depth", str(depth or 2)],
            cwd=repo_path,
            capture_output=True, text=True, timeout=120
        )
        out = result.stdout
        # Parse summary
        summary = ""
        nodes_impacted = 0
        files_affected = 0
        for line in out.splitlines():
            if "Blast radius for" in line:
                summary = line
            if "nodes impacted" in line:
                m = re.search(r"(\d+) node", line)
                if m: nodes_impacted = int(m.group(1))
            if "files affected" in line:
                m = re.search(r"(\d+) additional file", line)
                if m: files_affected = int(m.group(1))
        return {
            "ok": True,
            "summary": out[:500],
            "nodes_impacted": nodes_impacted,
            "files_affected": files_affected,
            "depth": depth or 2,
            "raw_output_snippet": out[:1200],
        }
    except Exception as e:
        return {"ok": False, "error": str(e)}

def main():
    if len(sys.argv) < 2:
        print(json.dumps({"ok": False, "error": "Usage: run-impact.py <class_name|file_path> [depth]"}))
        sys.exit(1)
    target = sys.argv[1]
    depth = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    # If target looks like a file path (contains / or \ or .java/.vue/.js), use directly
    if os.path.sep in target or any(target.endswith(ext) for ext in (".java",".vue",".js",".ts")):
        file_path = target
        repo = None
        # Find which repo contains this file
        for name, rpath in REPOS:
            if os.path.exists(os.path.join(rpath, file_path)) or os.path.exists(file_path):
                repo = name
                repo_path = rpath if os.path.exists(file_path) else os.path.join(rpath, file_path)
                full_path = file_path if os.path.exists(file_path) else os.path.join(rpath, file_path)
                file_path = full_path
                break
        if not repo:
            print(json.dumps({"ok": False, "error": f"File not found in any repo: {target}"}))
            sys.exit(1)
    else:
        # Treat as class name → resolve to file path
        repo, file_path = resolve_class_to_path(target)
        if not repo:
            print(json.dumps({"ok": False, "error": f"Class/entity not found in any CRG graph: {target}"}))
            sys.exit(1)
    # Get the actual repo root path
    repo_path = [p for r, p in REPOS if r == repo][0]
    r = run_impact(file_path, depth, repo_path)
    r["repo"] = repo
    r["file"] = file_path
    print(json.dumps(r, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
