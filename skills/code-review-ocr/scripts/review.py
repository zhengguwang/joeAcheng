"""
Code Review OCR — 审查包装脚本（委托模式）

用法：
  python review.py delegate [--repo <path>]    # diff 审查预览 + 规则
  python review.py scan [--path <path>]          # 全量扫描（文件发现 + 规则匹配）
  python review.py scan --list-files <path>      # 仅列出代码文件
  python review.py rule <文件1> ...              # 获取审查规则
  python review.py check <文件>                  # 检查单文件匹配的规则

环境变量：
  NODE_PATH   覆盖 Node.js 路径（默认自动探测）
  OCR_PATH    覆盖 OCR 入口路径
"""

import sys
import subprocess
import json
import os
import fnmatch
from pathlib import Path


# ---- 路径自动探测 ----

def _find_node() -> str:
    """自动探测 node 路径"""
    env = os.environ.get("NODE_PATH")
    if env:
        return env
    candidates = [
        r"C:\Users\209548\.workbuddy\binaries\node\versions\22.22.2\node.exe",
        r"C:\Program Files\nodejs\node.exe",
    ]
    for p in candidates:
        if os.path.isfile(p):
            return p
    # 兜底：PATH 中查找
    for d in os.environ.get("PATH", "").split(os.pathsep):
        p = os.path.join(d, "node.exe")
        if os.path.isfile(p):
            return p
    return "node"  # 最后尝试系统 PATH


def _find_ocr() -> str:
    """自动探测 OCR 入口"""
    env = os.environ.get("OCR_PATH")
    if env:
        return env
    node_root = os.path.dirname(os.path.dirname(_find_node()))
    candidates = [
        os.path.join(node_root, "node_modules", "@alibaba-group", "open-code-review", "bin", "ocr.js"),
        # 全局 node_modules
        os.path.expanduser("~/.workbuddy/binaries/node/versions/22.22.2/node_modules/@alibaba-group/open-code-review/bin/ocr.js"),
    ]
    ns = os.environ.get("NODE_PATH")
    if ns:
        d = os.path.dirname(os.path.dirname(ns)) if os.path.isfile(ns) else ns
        candidates.insert(0, os.path.join(d, "node_modules", "@alibaba-group", "open-code-review", "bin", "ocr.js"))
    for p in candidates:
        if os.path.isfile(p):
            return p
    return ""


NODE = _find_node()
OCR = _find_ocr()


# --- 支持的代码文件扩展名 ---

CODE_EXTENSIONS = {
    ".py", ".js", ".ts", ".tsx", ".jsx", ".java", ".go", ".rs", ".rb",
    ".php", ".c", ".cpp", ".h", ".hpp", ".cs", ".swift", ".kt", ".scala",
    ".sh", ".bat", ".ps1", ".yaml", ".yml", ".json", ".toml", ".xml",
    ".sql", ".graphql", ".proto", ".md", ".vue", ".svelte", ".css", ".scss",
}

IGNORE_DIRS = {
    "node_modules", ".git", "__pycache__", ".venv", "venv", "dist", "build",
    ".idea", ".vscode", ".code-review-graph",
}


def _is_code_file(path: str) -> bool:
    ext = os.path.splitext(path)[1].lower()
    return ext in CODE_EXTENSIONS


def _discover_files(root_dir: str, pattern: str = None) -> list:
    """发现目录下的所有代码文件"""
    files = []
    root = Path(root_dir).resolve()
    for p in root.rglob(pattern or "*"):
        if any(part in IGNORE_DIRS for part in p.parts):
            continue
        if p.is_file() and _is_code_file(str(p)):
            files.append(str(p))
    return sorted(files)


def _is_git_repo(path: str) -> bool:
    return os.path.isdir(os.path.join(path, ".git"))


# ---- OCR 命令执行 ----

def run_ocr(*args, cwd=None):
    """执行 OCR 命令，返回 stdout"""
    if not OCR or not os.path.isfile(OCR):
        return "", "ERROR: OCR CLI 未安装或未找到", 2
    cmd = [NODE, OCR] + list(args)
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            cwd=cwd or os.getcwd(),
            timeout=60,
        )
        return result.stdout, result.stderr, result.returncode
    except subprocess.TimeoutExpired:
        return "", "ERROR: 命令执行超时 (60s)", 1
    except FileNotFoundError as e:
        return "", f"ERROR: Node.js 未找到: {e}", 1


# ---- 子命令 ----

def cmd_delegate(args):
    """ocr delegate preview / rule"""
    cwd = None
    rest = list(args)

    if "--repo" in rest:
        idx = rest.index("--repo")
        if idx + 1 < len(rest):
            cwd = rest[idx + 1]
            rest = rest[:idx] + rest[idx + 2:]
        else:
            print("ERROR: --repo 需要指定一个路径参数")
            return 1

    target_dir = cwd or os.getcwd()
    if not _is_git_repo(target_dir):
        print(f"WARN: {target_dir} 不是 git 仓库，委托模式需要 git 上下文")
        print("提示：使用 `scan` 命令做无 git 全量扫描")
        return 1

    if not rest or rest[0] == "preview":
        stdout, stderr, code = run_ocr("delegate", "preview", "--repo", target_dir)
        print(stdout if stdout else (stderr or "(no output)"))
        return code
    elif rest[0] == "rule":
        files = rest[1:]
        if not files:
            print("用法: review.py delegate rule <文件1> <文件2> ...")
            return 1
        stdout, stderr, code = run_ocr("delegate", "rule", *files)
        print(stdout if stdout else (stderr or "(no output)"))
        return code
    else:
        print(f"未知子命令: {rest[0]}")
        return 1


def cmd_scan(args):
    """
    全量扫描——无需 API Key，无 git 依赖。
    流程：发现文件 → 尝试获取规则 → 输出给 WorkBuddy 做推理审查。
    """
    target_path = None
    listing_only = False
    rest = list(args)

    if "--list-files" in rest:
        listing_only = True
        idx = rest.index("--list-files")
        if idx + 1 < len(rest):
            target_path = rest[idx + 1]
            rest = rest[:idx] + rest[idx + 2:]
        else:
            target_path = os.getcwd()
            rest = rest[:idx]

    if "--path" in rest:
        idx = rest.index("--path")
        if idx + 1 < len(rest):
            target_path = rest[idx + 1]
            rest = rest[:idx] + rest[idx + 2:]

    target_dir = target_path or os.getcwd()
    if not os.path.isdir(target_dir):
        print(f"ERROR: 找不到目录: {target_dir}")
        return 1

    # 发现代码文件
    files = _discover_files(target_dir)

    if not files:
        print(f"# Scan: {target_dir}")
        print("- 未发现可审查的代码文件")
        return 0

    # 列出文件
    print(f"# Scan: {target_dir}")
    print(f"- 发现 {len(files)} 个代码文件\n")
    for f in files:
        rel = os.path.relpath(f, target_dir)
        size = os.path.getsize(f)
        print(f"  [{size:>6}B] {rel}")

    if listing_only:
        return 0

    # 尝试获取 OCR 规则（仅在 git 仓库中可用）
    if _is_git_repo(target_dir):
        print(f"\n## 审查规则")
        try:
            stdout, stderr, code = run_ocr("delegate", "rule", *files[:20], cwd=target_dir)
            if stdout:
                print(stdout)
            if stderr and "no valid LLM" not in stderr:
                print(f"STDERR: {stderr}", file=sys.stderr)
        except Exception as e:
            print(f"(规则获取跳过: {e})")
    else:
        print(f"\n## 审查规则")
        print("(当前目录不是 git 仓库，跳过 OCR 规则获取)")
        print("WorkBuddy 将直接基于代码审查清单进行分析")

    print(f"\n## 建议")
    print("WorkBuddy 应依次读取上述文件并使用自身 LLM 做推理审查，")
    print("输出 🔴 blocker / 🟡 suggestion / 💭 nit 格式的评论。")

    return 0


def cmd_check(args):
    """检查某文件适用哪些规则"""
    if not args:
        print("用法: review.py check <文件路径>")
        return 1
    target = args[0]
    if not os.path.isfile(target):
        print(f"ERROR: 找不到文件: {target}")
        return 1

    # 找到文件所在 git 仓库根目录
    repo_dir = os.getcwd()
    if _is_git_repo(os.path.dirname(target)):
        repo_dir = os.path.dirname(target)
    elif _is_git_repo(target):
        repo_dir = target
    # fallback: 逐级向上找 .git
    else:
        p = Path(target).parent
        for parent in p.parents:
            if (parent / ".git").is_dir():
                repo_dir = str(parent)
                break

    stdout, stderr, code = run_ocr("rules", "check", target, cwd=repo_dir)
    if stdout:
        print(stdout)
    if stderr:
        print(f"STDERR: {stderr}", file=sys.stderr)
    return code


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help", "--version"):
        if len(sys.argv) > 1 and sys.argv[1] == "--version":
            print("review.py v1.0.1 (code-review-ocr)")
            return
        print(__doc__)
        return

    command = sys.argv[1]
    args = sys.argv[2:]

    commands = {
        "delegate": cmd_delegate,
        "scan": cmd_scan,
        "check": cmd_check,
        "rule": lambda a: cmd_delegate(["rule"] + a),
    }

    handler = commands.get(command)
    if handler:
        code = handler(args)
        sys.exit(code)
    else:
        print(f"未知命令: {command}")
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
