#!/usr/bin/env python3
"""CSS CRG Gate: 变更风险分析入口。遍历 repo 跑 detect-changes --brief。"""
import subprocess, sys, os, json, re

VENV_PY = r"C:/Users/209548/.workbuddy/binaries/python/envs/default/Scripts/python.exe"
CRG_MOD = "code_review_graph"
REPOS = {
    "css-cloud-api": {
        "path": r"C:/Users/209548/WorkBuddy/2026-06-29-14-01-22/css-repos/css-cloud-api",
        "type": "Java Spring Boot",
    },
    "css-web": {
        "path": r"C:/Users/209548/WorkBuddy/2026-06-29-14-01-22/css-repos/css-web",
        "type": "Vue",
    },
    "css-service-hall": {
        "path": r"C:/Users/209548/WorkBuddy/2026-06-29-14-01-22/css-repos/css-service-hall",
        "type": "UniApp",
    },
    "css-app": {
        "path": r"C:/Users/209548/WorkBuddy/2026-06-29-14-01-22/css-repos/css-app",
        "type": "UniApp",
    },
}

def has_graph(repo_path):
    return os.path.isdir(os.path.join(repo_path, ".code-review-graph"))

def has_git(repo_path):
    return os.path.isdir(os.path.join(repo_path, ".git"))

def run_detect_changes(repo_path, repo_name):
    """Run detect-changes --brief and parse key metrics."""
    try:
        result = subprocess.run(
            [VENV_PY, "-m", CRG_MOD, "detect-changes", "--brief"],
            cwd=repo_path,
            capture_output=True, text=True, timeout=300
        )
        out = result.stdout + result.stderr
        # Parse key metrics
        changed_files = re.search(r"(\d+) changed file", out)
        changed_funcs = re.search(r"(\d+) changed function", out)
        risk = re.search(r"risk score: ([\d.]+)", out)
        untested = re.search(r"Untested: (.+)", out)
        tokens = re.search(r"Full context would be:\s+([\d,]+)", out)
        saved = re.search(r"Saved:\s+([\d,]+)", out)
        saved_pct = re.search(r"\(~(\d+)%\)", out)
        return {
            "repo": repo_name,
            "ok": True,
            "changed_files": int(changed_files.group(1)) if changed_files else 0,
            "changed_funcs": int(changed_funcs.group(1)) if changed_funcs else 0,
            "risk_score": float(risk.group(1)) if risk else 0,
            "untested": [x.strip() for x in untested.group(1).split(",")] if untested else [],
            "tokens_full": int(tokens.group(1).replace(",", "")) if tokens else 0,
            "tokens_saved": int(saved.group(1).replace(",", "")) if saved else 0,
            "tokens_pct": int(saved_pct.group(1)) if saved_pct else 0,
            "raw_output": out[:800],
        }
    except Exception as e:
        return {"repo": repo_name, "ok": False, "error": str(e)}

def main():
    target = sys.argv[1] if len(sys.argv) > 1 else None
    results = []
    for name, info in REPOS.items():
        if target and target != name:
            continue
        if not has_graph(info["path"]):
            results.append({"repo": name, "ok": False, "error": "no CRG graph"})
            continue
        if not has_git(info["path"]):
            results.append({"repo": name, "ok": False, "error": "no git repo (disable detect-changes, use impact instead)"})
            continue
        r = run_detect_changes(info["path"], name)
        results.append(r)
    print(json.dumps(results, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
