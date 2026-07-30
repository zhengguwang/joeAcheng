#!/usr/bin/env python3
"""CSS CRG 增量更新：git add → code-review-graph update --skip-flows --brief"""
import subprocess, sys, os, json

VENV_PY = r"C:/Users/209548/.workbuddy/binaries/python/envs/default/Scripts/python.exe"
CRG_MOD = "code_review_graph"
REPOS = {
    "css-cloud-api": r"C:/Users/209548/WorkBuddy/2026-06-29-14-01-22/css-repos/css-cloud-api",
    "css-web": r"C:/Users/209548/WorkBuddy/2026-06-29-14-01-22/css-repos/css-web",
    "css-service-hall": r"C:/Users/209548/WorkBuddy/2026-06-29-14-01-22/css-repos/css-service-hall",
    "css-app": r"C:/Users/209548/WorkBuddy/2026-06-29-14-01-22/css-repos/css-app",
}

def has_graph(rpath): return os.path.isdir(os.path.join(rpath, ".code-review-graph"))
def has_git(rpath): return os.path.isdir(os.path.join(rpath, ".git"))

def main():
    target = sys.argv[1] if len(sys.argv) > 1 else None
    results = []
    for name, rpath in REPOS.items():
        if target and target != name:
            continue
        if not has_graph(rpath):
            continue
        if not has_git(rpath):
            results.append({"repo": name, "ok": False, "error": "no git"})
            continue
        # Step 1: git add
        subprocess.run(["git", "add", "."], cwd=rpath, capture_output=True)
        # Step 2: crg update
        try:
            r = subprocess.run(
                [VENV_PY, "-m", CRG_MOD, "update", "--skip-flows", "--skip-postprocess", "--brief"],
                cwd=rpath, capture_output=True, text=True, timeout=300
            )
            out = r.stdout + r.stderr
            results.append({
                "repo": name, "ok": True,
                "output": out[:500],
                "duration_sec": "see START/END markers in full output",
            })
        except Exception as e:
            results.append({"repo": name, "ok": False, "error": str(e)})
    print(json.dumps(results, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
