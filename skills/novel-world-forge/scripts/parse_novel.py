# -*- coding: utf-8 -*-
"""
结构解析长篇小说：切章、切卷、产出 TOC 与各卷行区间。
用法: python parse_novel.py <小说路径.txt> <输出目录> <书名>
例:   python parse_novel.py "E:/BOOK/神墓.txt" ./out "神墓"
"""
import re, os, sys

if len(sys.argv) >= 4:
    SRC, OUT_DIR, TITLE = sys.argv[1], sys.argv[2], sys.argv[3]
elif len(sys.argv) == 3:
    SRC, OUT_DIR, TITLE = sys.argv[1], sys.argv[2], os.path.splitext(os.path.basename(sys.argv[1]))[0]
else:
    SRC = r"E:/其他/BOOK/神墓.txt"
    OUT_DIR = r"C:/Users/209548/WorkBuddy/2026-07-08-14-05-46/novel-shenmu-data"
    TITLE = "神墓"
os.makedirs(OUT_DIR, exist_ok=True)

with open(SRC, encoding="utf-8", errors="replace") as f:
    lines = f.readlines()

# 章标记（行首）
chap_re = re.compile(r"^第[一二三四五六七八九十百千零0-9]+章")
# 捕获章号+标题
chap_cap = re.compile(r"^第([一二三四五六七八九十百千零0-9]+)章\s*(.*)$")

# 第一步：找出所有章标记行号
chapters = []  # (line_idx, raw_num, title)
for i, ln in enumerate(lines):
    m = chap_cap.match(ln.strip())
    if m:
        chapters.append((i, m.group(1), m.group(2).strip()))

def cn2int(s):
    # 中文数字转 int。兼容两种写法：
    #  - 数位式（百以下）：第一章->1, 第十章->10, 第二十章->20, 第一百章->100
    #  - 数字串式（百以上，辰东常用）：第五一零章->510, 五一一->511, 五零九->509
    digits = {'零':0,'一':1,'二':2,'三':3,'四':4,'五':5,'六':6,'七':7,'八':8,'九':9}
    if s.isdigit():
        return int(s)
    # 纯数字字符（无 十百千）-> 当作十进制位串拼接
    if all(ch in digits for ch in s):
        return int(''.join(str(digits[ch]) for ch in s))
    section, curr = 0, 0
    for ch in s:
        if ch in digits:
            curr = digits[ch]
        elif ch == '十':
            curr = curr*10 if curr else 10
            section += curr; curr = 0
        elif ch == '百':
            section += curr*100; curr = 0
        elif ch == '千':
            section += curr*1000; curr = 0
    return section + curr

# 切卷：章号从 1 重新开始即新卷
volumes = []  # list of dict
cur_vol = None
prev_num = 0
for (li, raw, title) in chapters:
    n = cn2int(raw)
    if cur_vol is None or n <= prev_num:  # 首章 或 章号重置 -> 新卷
        if cur_vol:
            volumes.append(cur_vol)
        cur_vol = {"start_line": li, "chapters": []}
    cur_vol["chapters"].append((li, raw, title))
    prev_num = n
if cur_vol:
    volumes.append(cur_vol)

# 外篇：从文件头到第一个章标记之前
first_chap_line = chapters[0][0] if chapters else len(lines)
waipian_end = first_chap_line

# 给每卷计算行区间（含下一卷起始前）
vol_ranges = []
for idx, v in enumerate(volumes):
    s = v["start_line"]
    e = volumes[idx+1]["start_line"] if idx+1 < len(volumes) else len(lines)
    vol_ranges.append((idx+1, s, e, v["chapters"][0][2], len(v["chapters"])))

# 输出 TOC
toc_path = os.path.join(OUT_DIR, "toc.md")
with open(toc_path, "w", encoding="utf-8") as f:
    f.write(f"# 《{TITLE}》结构目录 (TOC)\n\n")
    f.write(f"- 总章数: {len(chapters)}\n")
    f.write(f"- 卷数(不含外篇): {len(volumes)}\n")
    f.write(f"- 外篇: 行 0–{waipian_end}\n\n")
    f.write("## 外篇\n")
    f.write(f"- 行区间: 0 – {waipian_end}\n\n")
    f.write("## 各卷\n\n")
    for (vi, s, e, first_title, cnt) in vol_ranges:
        f.write(f"### 第{vi}卷（首章：{first_title}）\n")
        f.write(f"- 行区间: {s} – {e}  （约 {e-s} 行 / {e-s} 行）\n")
        f.write(f"- 章数: {cnt}\n")
        f.write(f"- 章节抽样: " + " / ".join(c[2] for c in volumes[vi-1]["chapters"][:8]) + "\n\n")

print("TOC 写入:", toc_path)
print("总章数:", len(chapters), " 卷数:", len(volumes), " 外篇行:", waipian_end)
print("\n卷边界:")
for (vi, s, e, first_title, cnt) in vol_ranges:
    print(f"  V{vi}: 行 {s}-{e}  首章《{first_title}》  {cnt}章")
