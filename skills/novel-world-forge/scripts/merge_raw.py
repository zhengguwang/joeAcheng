# -*- coding: utf-8 -*-
"""合并神墓 V1-V6 的 raw 抽取为最终 references（按维度去重合并）。"""
import os, re, glob

RAW_DIR = r"C:/Users/209548/.workbuddy/skills/novel-shenmu/data/raw"
BASE = r"C:/Users/209548/.workbuddy/skills/novel-shenmu"
raws = sorted(glob.glob(os.path.join(RAW_DIR, "vol*.md")))

# 维度映射：section 名关键词 -> (输出子技能目录, 文件名, 标题, 块级别)
DIMS = {
    "人物": ("novel-shenmu-characters", "characters.md", "# 《神墓》人物表", "h2"),
    "剧情": ("novel-shenmu-plot", "plot.md", "# 《神墓》剧情线（按卷/弧）", "list"),
    "场景": ("novel-shenmu-scenes", "scenes.md", "# 《神墓》场景 / 地点", "h3"),
    "阵营": ("novel-shenmu-factions", "factions.md", "# 《神墓》阵营 / 组织", "h3"),
    "时间线": ("novel-shenmu-timeline", "timeline.md", "# 《神墓》时间线", "list"),
    "术语": ("novel-shenmu-glossary", "glossary.md", "# 《神墓》术语表", "h3"),
}

# 收集：dim -> list of (source_file, section_text)
buckets = {k: [] for k in DIMS}

sec_re = re.compile(r"^##\s+[一二三四五六七八九十百0-9]+[、．.]\s*(.+)$", re.M)
for rf in raws:
    with open(rf, encoding="utf-8") as f:
        text = f.read()
    # 按 "## N、xxx" 切分章节（N 可为中文数字）
    parts = re.split(r"(?m)^##\s+[一二三四五六七八九十百0-9]+[、．.]\s*.+$", text)
    heads = sec_re.findall(text)
    # parts[0] 是文件头，之后每段落对应一个 head
    for h, body in zip(heads, parts[1:]):
        for key in DIMS:
            if key in h:
                buckets[key].append((os.path.basename(rf), body))
                break

def split_h2(body):
    # 返回 [(name, block_text)]，name 取 "## X" 的 X
    blocks = []
    cur = None
    for line in body.splitlines():
        if re.match(r"^##\s+(?!\d)", line):
            if cur: blocks.append(cur)
            cur = [line]
        elif cur is not None:
            cur.append(line)
    if cur: blocks.append(cur)
    out = []
    for b in blocks:
        name = re.match(r"^##\s+(?!\d)\s*(.+)$", b[0]).group(1).strip()
        out.append((name, "\n".join(b)))
    return out

def split_h3(body):
    blocks = []
    cur = None
    for line in body.splitlines():
        if line.startswith("### "):
            if cur: blocks.append(cur)
            cur = [line]
        elif cur is not None:
            cur.append(line)
    if cur: blocks.append(cur)
    out = []
    for b in blocks:
        name = b[0][4:].strip()
        out.append((name, "\n".join(b)))
    return out

def split_list(body):
    # 收集编号列表项与 - 项
    items = []
    for line in body.splitlines():
        s = line.strip()
        if re.match(r"^\d+[\.、]", s) or s.startswith("- "):
            items.append(s)
    return items

# 合并输出
for key, (sub, fname, title, level) in DIMS.items():
    collected = buckets[key]
    out_path = os.path.join(BASE, sub, "references", fname)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    lines = [title, "",
             "> 由 novel-world-forge 后台深度抽取 V1–V6 真实原文合并去重生成（源：%s）。" % ", ".join(sorted(set(s for s,_ in collected))),
             ""]
    if level == "h2":  # 人物
        seen = {}
        order = []
        for src, body in collected:
            for name, blk in split_h2(body):
                if name not in seen:
                    seen[name] = blk
                    order.append(name)
        for name in order:
            lines.append(seen[name]); lines.append("")
        lines.append("\n*（次要/群像条目已并入对应卷抽取；后续卷将持续补全。）*")
    elif level == "h3":  # 场景/阵营/术语
        seen = {}
        order = []
        for src, body in collected:
            for name, blk in split_h3(body):
                if name not in seen:
                    seen[name] = blk
                    order.append(name)
        for name in order:
            lines.append(seen[name]); lines.append("")
    else:  # list: 剧情/时间线
        items = []
        for src, body in collected:
            items.extend(split_list(body))
        for it in items:
            lines.append(it)
        lines.append("")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

print("合并完成。各维度条目数：")
for key in DIMS:
    if DIMS[key][3] == "list":
        n = len([i for s,b in buckets[key] for i in split_list(b)])
    elif DIMS[key][3] == "h2":
        n = len({nm for s,b in buckets[key] for nm,_ in split_h2(b)})
    else:
        n = len({nm for s,b in buckets[key] for nm,_ in split_h3(b)})
    print(f"  {key}: {n}")
