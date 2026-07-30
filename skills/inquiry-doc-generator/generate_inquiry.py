#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
询价书生成助手：将「商务技术需求文件」套入公司标准「采购询价书模板」，产出对应本项目的询价书。

输入：
  - 需求文件 .docx  （含 A–Q 占位符表 + 第二章技术内容 + 分部分项报价表）
  - 模板 .docx       （附件3 采购询价书，含 UWB 专属技术内容，将被替换）
  - mapping.yaml     （A–Q → 字段映射配置）

输出：
  - 采购询价书_{项目简称}.docx

用法：
  python generate_inquiry.py --requirements 需求.docx --template 模板.docx \
         --output 产出.docx --mapping mapping.yaml
"""
import argparse
import copy
import os
import sys

from docx import Document
from docx.oxml.ns import qn
import yaml

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


# ----------------------------------------------------------------------------
# 基础 XML 文本工具
# ----------------------------------------------------------------------------
def elem_text(el):
    """取元素内全部 w:t 文本。"""
    return "".join(t.text or "" for t in el.iter(qn("w:t")))


def tr_text(tr):
    return elem_text(tr)


def body_direct_children(body):
    """返回 body 的直接子元素（w:p / w:tbl）。"""
    return [c for c in body if c.tag in (qn("w:p"), qn("w:tbl"))]


def find_body_para(body, text, exact=True):
    """在 body 直接子段落中按文本定位段落元素。"""
    for c in body_direct_children(body):
        if c.tag != qn("w:p"):
            continue
        t = elem_text(c)
        if (exact and t == text) or (not exact and text in t):
            return c
    return None


# ----------------------------------------------------------------------------
# 段落级文本替换（保留首 run 格式）
# ----------------------------------------------------------------------------
def replace_in_para_el(p_el, old, new):
    full = elem_text(p_el)
    if old not in full:
        return False
    new_full = full.replace(old, new)
    runs = p_el.findall(qn("w:r"))
    if runs:
        runs[0].text = new_full
        for r in runs[1:]:
            r.text = ""
    else:
        # 无 run，新建
        new_run = p_el.makeelement(qn("w:r"), {})
        t = new_run.makeelement(qn("w:t"), {qn("xml:space"): "preserve"})
        t.text = new_full
        new_run.append(t)
        p_el.append(new_run)
    return True


def all_para_elements(doc):
    """返回文档所有段落元素（正文 + 表格单元格内）。"""
    pars = [p._p for p in doc.paragraphs]
    for tbl in doc.tables:
        for row in tbl.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    pars.append(p._p)
    return pars


# ----------------------------------------------------------------------------
# 解析需求文件
# ----------------------------------------------------------------------------
def parse_aq(req_doc):
    """定位「占位符/关键占位词」表，返回 {A:.., B:.., ...}。"""
    for tbl in req_doc.tables:
        rows = tbl.rows
        if not rows:
            continue
        header = [c.text.strip() for c in rows[0].cells]
        if header[:2] == ["占位符", "关键占位词"] or (
            "占位符" in header and "关键占位词" in header
        ):
            aq = {}
            for r in rows[1:]:
                cells = [c.text.strip() for c in r.cells]
                if len(cells) >= 2 and cells[0]:
                    aq[cells[0]] = cells[1]
            return aq
    return {}


def collect_tech_block(req_doc):
    """收集需求文件「第二章 技术内容」之后到「分部分项报价表」之前的元素。"""
    body = req_doc.element.body
    children = body_direct_children(body)
    start = None
    end = None
    for i, c in enumerate(children):
        t = elem_text(c)
        if start is None and t.strip() == "第二章 技术内容":
            start = i
        if start is not None and "分部分项报价表" in t:
            end = i
            break
    if start is None or end is None:
        return []
    block = children[start + 1 : end]
    # 去掉开头的“技术内容”子标题，避免与“第二章 技术内容”重复
    while block and elem_text(block[0]).strip() == "技术内容":
        block.pop(0)
    return block


def find_quote_table(doc):
    """找表头含「含税单价」的表（分部分项报价表）。"""
    for tbl in doc.tables:
        if tbl.rows and "含税单价" in tbl.rows[0].cells[0].text + "".join(
            c.text for c in tbl.rows[0].cells
        ):
            return tbl
    return None


def quote_data_rows(tbl):
    """返回报价表中「表头」与「合计」之间的数据行元素。"""
    trs = tbl._tbl.findall(qn("w:tr"))
    if not trs:
        return []
    # 表头：第一个含「含税单价」的 tr
    header_idx = 0
    for i, tr in enumerate(trs):
        if "含税单价" in tr_text(tr):
            header_idx = i
            break
    # 合计行
    heji_idx = None
    for i, tr in enumerate(trs):
        if "合计" in tr_text(tr):
            heji_idx = i
            break
    if heji_idx is None:
        heji_idx = len(trs)
    return trs[header_idx + 1 : heji_idx]


# ----------------------------------------------------------------------------
# 模板替换
# ----------------------------------------------------------------------------
def render(s, AQ, project):
    s = s.replace("{project}", project)
    for k, v in AQ.items():
        s = s.replace("{" + k + "}", v)
    return s


def apply_field_replaces(tpl_doc, mapping, AQ, project, overview):
    replaces = mapping.get("field_replace", [])
    for item in replaces:
        anchor = item["anchor"]
        new = item["new"]
        is_overview = "OVERVIEW" in new
        if is_overview:
            new = overview
        else:
            new = render(new, AQ, project)
        applied = 0
        for p_el in all_para_elements(tpl_doc):
            if anchor in elem_text(p_el):
                if is_overview:
                    replace_in_para_el(p_el, elem_text(p_el), new)
                else:
                    replace_in_para_el(p_el, anchor, new)
                applied += 1
        if applied == 0:
            print(f"  [warn] 锚点未命中，跳过: {anchor[:20]}...")


def apply_word_replaces(tpl_doc, mapping, AQ, project):
    for item in mapping.get("word_replace", []):
        old = item["old"]
        new = render(item["new"], AQ, project)
        for p_el in all_para_elements(tpl_doc):
            if old in elem_text(p_el):
                replace_in_para_el(p_el, old, new)


def apply_title_and_global(tpl_doc, mapping, AQ, project):
    old_proj = mapping.get("global_replace_old", "")
    if old_proj:
        for p_el in all_para_elements(tpl_doc):
            if old_proj in elem_text(p_el):
                replace_in_para_el(p_el, old_proj, project)
    # 标题两行：替换文档中所有精确匹配该行的段落（标题页 + 第三章报价文件格式块等）
    body = tpl_doc.element.body
    for line_key, repl_key in (("title_old_line1", "title_line1"), ("title_old_line2", "title_line2")):
        line = mapping.get(line_key)
        if not line:
            continue
        repl = render(mapping.get(repl_key, ""), AQ, project)
        hit = 0
        for c in body_direct_children(body):
            if c.tag == qn("w:p") and elem_text(c).strip() == line:
                replace_in_para_el(c, line, repl)
                hit += 1
        if hit == 0:
            print(f"  [warn] 标题行未命中: {line}")
        else:
            print(f"  标题行替换 {hit} 处: {line}")


def apply_payment(tpl_doc, mapping, AQ):
    pay = mapping.get("payment")
    if not pay:
        return
    anchor = pay["anchor"]
    L = AQ.get("L", "")
    # 拆分 L：按中文逗号切三段
    clauses = [c.strip().rstrip("。") for c in L.split("，") if c.strip()]
    # 定位 (1) 节点段落
    target = None
    for p_el in all_para_elements(tpl_doc):
        if anchor in elem_text(p_el):
            target = p_el
            break
    if target is None:
        print("  [warn] 付款节点锚点未命中，跳过")
        return
    # (1)(2)(3) 为连续三个段落
    siblings = []
    nxt = target
    while nxt is not None and len(siblings) < 3:
        siblings.append(nxt)
        nxt = nxt.getnext()
        if nxt is not None and nxt.tag != qn("w:p"):
            nxt = None
    for i, p_el in enumerate(siblings[:3]):
        if i < len(clauses):
            new_text = pay["node_template"].format(idx=i + 1, clause=clauses[i])
            replace_in_para_el(p_el, elem_text(p_el), new_text)


def apply_email(tpl_doc, mapping, AQ, project):
    email = mapping.get("email")
    if not email:
        return
    text = render(email["text"], AQ, project)
    # 找到“联系电话：{O}”段落，其后插入新段
    O = AQ.get("O", "")
    anchor_text = "联系电话：" + O
    body = tpl_doc.element.body
    target = find_body_para(body, anchor_text, exact=False)
    if target is None:
        print("  [warn] 联系电话段落未命中，邮箱未插入")
        return
    new_p = copy.deepcopy(target)
    # 清空并设置文本
    for r in new_p.findall(qn("w:r")):
        r.text = ""
    if new_p.findall(qn("w:r")):
        new_p.findall(qn("w:r"))[0].text = text
    else:
        run = new_p.makeelement(qn("w:r"), {})
        t = run.makeelement(qn("w:t"), {qn("xml:space"): "preserve"})
        t.text = text
        run.append(t)
        new_p.append(run)
    target.addnext(new_p)


def replace_chapter2(tpl_doc, tech_block):
    """用需求技术内容块替换模板第二章（保留“第二章 技术内容”标题）。"""
    if not tech_block:
        print("  [warn] 未收集到技术内容块，跳过第二章替换")
        return
    body = tpl_doc.element.body
    ch2 = find_body_para(body, "第二章 技术内容", exact=True)
    ch3 = find_body_para(body, "第三章 报价文件格式", exact=True)
    if ch2 is None or ch3 is None:
        print("  [warn] 未找到第二章/第三章标题，跳过技术内容替换")
        return
    children = body_direct_children(body)
    ch2_i = children.index(ch2)
    ch3_i = children.index(ch3)
    # 删除二者之间的 UWB 内容
    to_remove = children[ch2_i + 1 : ch3_i]
    for el in to_remove:
        body.remove(el)
    # 插入需求内容块（保持顺序）
    prev = ch2
    for el in tech_block:
        clone = copy.deepcopy(el)
        prev.addnext(clone)
        prev = clone


def replace_quote_table(tpl_doc, req_doc):
    """用需求报价表数据行替换模板第三章分项报价表。"""
    tpl_tbl = find_quote_table(tpl_doc)
    req_tbl = find_quote_table(req_doc)
    if tpl_tbl is None:
        print("  [warn] 模板未找到分项报价表，跳过")
        return
    if req_tbl is None:
        print("  [warn] 需求文件未找到分项报价表，跳过")
        return
    data_rows = quote_data_rows(req_tbl)
    if not data_rows:
        print("  [warn] 需求报价表无数据行，跳过")
        return
    tbl_el = tpl_tbl._tbl
    trs = tbl_el.findall(qn("w:tr"))
    heji_idx = None
    for i, tr in enumerate(trs):
        if "合计" in tr_text(tr):
            heji_idx = i
            break
    if heji_idx is None:
        print("  [warn] 模板报价表未找到合计行，跳过")
        return
    # 删除旧数据行
    for i in range(heji_idx - 1, 0, -1):
        tbl_el.remove(trs[i])
    # 重新定位合计行（上面的 trs 已失效）
    heji_tr = None
    for tr in tbl_el.findall(qn("w:tr")):
        if "合计" in tr_text(tr):
            heji_tr = tr
            break
    # 插入新数据行（保持顺序）
    for tr in data_rows:
        heji_tr.addprevious(copy.deepcopy(tr))


# ----------------------------------------------------------------------------
# 主流程
# ----------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--requirements", required=True)
    ap.add_argument("--template", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--mapping", required=True)
    ap.add_argument(
        "--override",
        default=None,
        help="可选：覆盖 A–Q 占位符的 YAML 文件（键=占位符, 值=新内容），不动源文件。",
    )
    args = ap.parse_args()

    with open(args.mapping, "r", encoding="utf-8") as f:
        mapping = yaml.safe_load(f)

    print(f"[1/6] 读取需求文件：{args.requirements}")
    req_doc = Document(args.requirements)
    AQ = parse_aq(req_doc)
    if not AQ:
        print("  [error] 未找到 A–Q 占位符表，请确认需求文件格式。")
        sys.exit(1)
    print(f"  A–Q 解析到 {len(AQ)} 个占位符：", {k: AQ[k][:12] for k in AQ})

    # 可选：用 override YAML 覆盖部分占位符（不改动源文件）
    if args.override:
        with open(args.override, "r", encoding="utf-8") as f:
            ov = yaml.safe_load(f) or {}
        AQ.update({k: str(v) for k, v in ov.items()})
        print(f"  override 覆盖 {len(ov)} 个占位符：", {k: AQ[k][:12] for k in ov})

    # 一致性校验：A–Q 的 B/C（项目名/子项）前缀应出现在正文技术内容中
    tech_block = collect_tech_block(req_doc)
    tech_text = " ".join(elem_text(c) for c in tech_block)
    for key in ("B", "C"):
        val = AQ.get(key, "").strip()
        if val and val[:10] not in tech_text:
            print(
                f"  [warn] A–Q[{key}]={val!r} 的前缀未出现在需求文件正文技术内容中，"
                f"可能是占位符未随项目更新，请核对。"
            )

    project = render(mapping["project_name"], AQ, "")
    print(f"  项目名称 = {project}")

    print(f"[2/6] 读取模板：{args.template}")
    tpl_doc = Document(args.template)

    overview = render(mapping.get("overview", "{project}"), AQ, project)

    print("[3/6] 字段替换（询价函）...")
    apply_field_replaces(tpl_doc, mapping, AQ, project, overview)
    apply_word_replaces(tpl_doc, mapping, AQ, project)
    apply_title_and_global(tpl_doc, mapping, AQ, project)
    apply_payment(tpl_doc, mapping, AQ)
    apply_email(tpl_doc, mapping, AQ, project)

    print("[4/6] 替换第二章技术内容...")
    tech_block = collect_tech_block(req_doc)
    print(f"  收集到 {len(tech_block)} 个元素")
    replace_chapter2(tpl_doc, tech_block)

    print("[5/6] 替换第三章分项报价表...")
    replace_quote_table(tpl_doc, req_doc)

    print(f"[6/6] 写出：{args.output}")
    out_dir = os.path.dirname(os.path.abspath(args.output))
    os.makedirs(out_dir, exist_ok=True)
    tpl_doc.save(args.output)
    print("完成。")


if __name__ == "__main__":
    main()
