#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build a styled, print-friendly implementation-proposal .docx from a JSON spec.

Usage:  python3 build_docx.py proposal.json output.docx

JSON schema: see ../templates/proposal.schema.json (and sample-proposal.json).
Design system (fonts/colors/diagram rules): see ../reference/design-system.md.

Light-color system throughout (light table headers + light code blocks) so the
document prints cleanly without heavy black ink blocks. Each requirement is its
own chapter; diagrams are embedded as PNG rendered from SVG via render_svg.py.
"""
import json
import os
import re
import sys
import tempfile

from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_svg import render_svg  # noqa: E402


def is_real_sql(s):
    """True only if the string contains an actual DDL/DML statement (not just comments)."""
    if not s:
        return False
    for line in s.split("\n"):
        t = line.strip()
        if not t or t.startswith("--"):
            continue
        if re.match(r"(?i)(ALTER|CREATE|UPDATE|INSERT|DELETE|DROP|TRUNCATE|RENAME)\b", t):
            return True
    return False

# ---- palette (all light fills; red used only for thin accents) ----
RED, INK, BODY, SLATE = "E4002B", "222831", "3C414C", "7A828F"
HEADBG, HEADTX, LABELBG, ZEBRA = "EEF1F5", "2B313A", "F4F6F8", "FAFBFC"
BORDER, CODEBG, CODEBD, CODETX = "E4E8EC", "F6F7F9", "E4E8EC", "2A2F38"
CALLOUTBG, AMBER, AMBERBG = "FCF4F5", "B45309", "FBF6EC"

SZ_TITLE, SZ_H1, SZ_H2, SZ_H3 = 19, 12.5, 10.5, 9.5
SZ_BODY, SZ_TABLE, SZ_CODE, SZ_CAP, SZ_NOTE = 9.5, 8.5, 8, 8, 8.5
CN_NUM = {1: "一", 2: "二", 3: "三", 4: "四", 5: "五", 6: "六", 7: "七", 8: "八",
          9: "九", 10: "十", 11: "十一", 12: "十二"}

_tmpdir = tempfile.mkdtemp()


def build(spec, out_path, font=None):
    cn = font or spec.get("font") or "微软雅黑"
    mono = spec.get("mono_font") or "Consolas"
    doc = Document()

    # default font
    normal = doc.styles["Normal"]
    normal.font.name = cn
    normal.font.size = Pt(SZ_BODY)
    normal.font.color.rgb = RGBColor.from_string(BODY)
    normal.paragraph_format.line_spacing = 1.45
    rf = normal.element.get_or_add_rPr().get_or_add_rFonts()
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(a), cn)

    sec = doc.sections[0]
    sec.page_height, sec.page_width = Cm(29.7), Cm(21)
    sec.top_margin = sec.bottom_margin = Cm(2.3)
    sec.left_margin = sec.right_margin = Cm(2.4)
    usable = 21 - 2.4 * 2  # 16.2cm

    # ---------- helpers ----------
    def shade(pr, fill):
        s = OxmlElement("w:shd")
        s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), fill)
        pr.append(s)

    def fr(r, size=SZ_BODY, bold=False, color=BODY, f=None):
        f = f or cn
        r.font.name = f; r.font.size = Pt(size); r.font.bold = bold
        r.font.color.rgb = RGBColor.from_string(color)
        rfx = r._element.get_or_add_rPr().get_or_add_rFonts()
        for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            rfx.set(qn(a), f)

    def pborders(p, **edges):
        pPr = p._p.get_or_add_pPr(); bd = OxmlElement("w:pBdr")
        for edge in ("top", "left", "bottom", "right"):
            if edge in edges:
                sz, color = edges[edge]
                e = OxmlElement("w:" + edge)
                e.set(qn("w:val"), "single"); e.set(qn("w:sz"), str(sz))
                e.set(qn("w:space"), "5"); e.set(qn("w:color"), color); bd.append(e)
        pPr.append(bd)

    def tborders(t, color=BORDER, sz=4):
        b = OxmlElement("w:tblBorders")
        for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
            e = OxmlElement("w:" + edge)
            e.set(qn("w:val"), "single"); e.set(qn("w:sz"), str(sz))
            e.set(qn("w:space"), "0"); e.set(qn("w:color"), color); b.append(e)
        t._tbl.tblPr.append(b)

    def cell_top(cell, color, sz):
        tcPr = cell._tc.get_or_add_tcPr()
        bd = tcPr.find(qn("w:tcBorders"))
        if bd is None:
            bd = OxmlElement("w:tcBorders"); tcPr.append(bd)
        ex = bd.find(qn("w:top"))
        if ex is not None:
            bd.remove(ex)
        top = OxmlElement("w:top")
        top.set(qn("w:val"), "single"); top.set(qn("w:sz"), str(sz))
        top.set(qn("w:space"), "0"); top.set(qn("w:color"), color)
        bd.insert(0, top)

    def cell_margins(t, top=36, left=100, bottom=36, right=100):
        mar = OxmlElement("w:tblCellMar")
        for edge, v in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
            e = OxmlElement("w:" + edge); e.set(qn("w:w"), str(v)); e.set(qn("w:type"), "dxa")
            mar.append(e)
        t._tbl.tblPr.append(mar)

    def sp(p, before=0, after=4, line=None):
        pf = p.paragraph_format; pf.space_before = Pt(before); pf.space_after = Pt(after)
        if line:
            pf.line_spacing = line
        return p

    def h2(text):
        p = doc.add_paragraph(); sp(p, 10, 3); fr(p.add_run(text), SZ_H2, True, INK)

    def h3(text):
        p = doc.add_paragraph(); sp(p, 7, 2)
        fr(p.add_run("▌ "), SZ_H3, True, RED); fr(p.add_run(text), SZ_H3, True, INK)

    def para(text, color=BODY, size=SZ_BODY, before=0, after=4):
        if not text:
            return
        p = doc.add_paragraph(); sp(p, before, after, 1.5); fr(p.add_run(text), size, False, color)

    def bullet(text):
        p = doc.add_paragraph(style="List Bullet"); sp(p, 0, 2, 1.4)
        fr(p.add_run(text), SZ_BODY, False, BODY)

    def callout(text, color=RED, bg=CALLOUTBG, label=None):
        if not text:
            return
        p = doc.add_paragraph(); sp(p, 4, 5, 1.5)
        shade(p._p.get_or_add_pPr(), bg); pborders(p, left=(18, color))
        p.paragraph_format.left_indent = Pt(9)
        if label:
            fr(p.add_run(label + "　"), SZ_BODY, True, color)
        fr(p.add_run(text), SZ_BODY, False, BODY)

    def code_block(code, lang=None):
        if not code:
            return
        if lang:
            lp = doc.add_paragraph(); sp(lp, 3, 0); fr(lp.add_run(lang.upper()), 7, True, SLATE, mono)
        t = doc.add_table(rows=1, cols=1); t.alignment = WD_TABLE_ALIGNMENT.CENTER
        tborders(t, CODEBD, 4); cell_margins(t, 60, 140, 60, 140)
        cell = t.cell(0, 0); shade(cell._tc.get_or_add_tcPr(), CODEBG); cell.text = ""
        for k, line in enumerate(code.split("\n")):
            p = cell.paragraphs[0] if k == 0 else cell.add_paragraph()
            sp(p, 0, 0, 1.12); fr(p.add_run(line if line != "" else " "), SZ_CODE, False, CODETX, mono)
        sp(doc.add_paragraph(), 0, 2)

    def table(rows, widths=None, header=True, kv=False, size=SZ_TABLE):
        rows = [[("" if c is None else str(c)) for c in r] for r in rows]
        t = doc.add_table(rows=len(rows), cols=len(rows[0]))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
        tborders(t); cell_margins(t)
        for i, row in enumerate(rows):
            for j, val in enumerate(row):
                cell = t.cell(i, j); cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                cell.text = ""; p = cell.paragraphs[0]; sp(p, 1, 1, 1.2)
                m = len(val) >= 2 and val.startswith("`") and val.endswith("`")
                disp = val.strip("`") if m else val
                is_head = (i == 0 and header)
                is_label = (kv and j % 2 == 0)
                color = HEADTX if is_head else (INK if is_label else BODY)
                fr(p.add_run(disp), size, is_head or is_label, color, mono if m else cn)
                if is_head:
                    shade(cell._tc.get_or_add_tcPr(), HEADBG)
                elif is_label:
                    shade(cell._tc.get_or_add_tcPr(), LABELBG)
                elif header and i % 2 == 0:
                    shade(cell._tc.get_or_add_tcPr(), ZEBRA)
        if header:
            for j in range(len(rows[0])):
                cell_top(t.cell(0, j), RED, 12)
        if widths:
            for j, w in enumerate(widths):
                for i in range(len(rows)):
                    t.cell(i, j).width = Cm(w)
        sp(doc.add_paragraph(), 0, 3)

    def image(svg_path, width_cm, caption=None):
        png = os.path.join(_tmpdir, "img_%d.png" % (abs(hash(svg_path)) % 10**8))
        try:
            render_svg(svg_path, png, scale=2.0)
        except Exception as e:
            image_placeholder("无法渲染图形：%s（%s）" % (os.path.basename(svg_path), e))
            return
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; sp(p, 4, 2)
        p.add_run().add_picture(png, width=Cm(width_cm))
        if caption:
            c = doc.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.CENTER; sp(c, 0, 8)
            fr(c.add_run(caption), SZ_CAP, False, SLATE)

    def image_placeholder(text):
        t = doc.add_table(rows=1, cols=1); t.alignment = WD_TABLE_ALIGNMENT.CENTER
        b = OxmlElement("w:tblBorders")
        for edge in ("top", "left", "bottom", "right"):
            e = OxmlElement("w:" + edge)
            e.set(qn("w:val"), "dashed"); e.set(qn("w:sz"), "4")
            e.set(qn("w:space"), "0"); e.set(qn("w:color"), "C7CDD6"); b.append(e)
        t._tbl.tblPr.append(b); cell_margins(t, 300, 140, 300, 140)
        cell = t.cell(0, 0); shade(cell._tc.get_or_add_tcPr(), "FCFCFD"); cell.text = ""
        p = cell.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; sp(p, 0, 0)
        fr(p.add_run(text), SZ_NOTE, False, SLATE)
        sp(doc.add_paragraph(), 0, 3)

    def req_heading(num, name):
        if num > 1:
            doc.add_page_break()
        p = doc.add_paragraph(); sp(p, 6, 4)
        fr(p.add_run("需求%s" % CN_NUM.get(num, num)), SZ_H1, True, RED)
        fr(p.add_run("　·　" + name), SZ_H1, True, INK)
        pborders(p, bottom=(6, RED))

    # ---------- cover ----------
    title = spec.get("title", "{{方案名称}}")
    t = doc.add_paragraph(); sp(t, 6, 8)
    fr(t.add_run("%s · 实现方案" % title), SZ_TITLE, True, INK)
    pborders(t, bottom=(6, INK))

    # ---------- requirements ----------
    for idx, req in enumerate(spec.get("requirements", []), start=1):
        name = req.get("name", "{{需求名称}}")
        req_heading(idx, name)

        h2("%d.1 需求说明" % idx)
        para(req.get("summary"), SLATE if req.get("summary", "").startswith("{{") else BODY)

        h2("%d.2 业务实现" % idx)
        para(req.get("approach"))
        for d in (req.get("decisions") or []):
            if isinstance(d, (list, tuple)):  # legacy [point, choice, reason]
                d = "，".join(str(x) for x in d)
            d = str(d).strip()
            if d and d[-1] not in "。！？.!?":
                d += "。"
            bullet(d)
        para(req.get("details"))
        para(req.get("edge_cases"))

        h2("%d.3 业务流程图" % idx)
        if req.get("flow_svg"):
            image(req["flow_svg"], 9.8, "图 %d-1　业务流程图" % idx)
        else:
            image_placeholder("在此插入本需求的业务流程图（样式见附录 / design-system）")

        h2("%d.4 数据流图" % idx)
        if req.get("dataflow_svg"):
            image(req["dataflow_svg"], usable, "图 %d-2　数据流图" % idx)
        else:
            image_placeholder("在此插入本需求的数据流图（样式见附录 / design-system）")

        h2("%d.5 接口变更" % idx)
        apis = req.get("apis") or []
        if not apis:
            para("本需求无接口变更。", SLATE)
        for api in apis:
            table([["接口名称", "方法", "路径"],
                   [api.get("name", ""), "`%s`" % api.get("method", ""),
                    "`%s`" % api.get("path", "")]], widths=[6.0, 2.6, 7.6])
            if api.get("note"):
                para(api["note"], SLATE)
            reqp = api.get("request") or []
            if reqp:
                para("请求参数", INK, SZ_BODY, 1, 2)
                table([["字段", "类型", "必填", "说明"]] + [list(r) for r in reqp],
                      widths=[3.0, 2.6, 1.6, 9.0])
            if api.get("response"):
                para("响应示例", INK, SZ_BODY, 1, 2)
                code_block(api["response"], lang="json")

        h2("%d.6 数据库变更" % idx)
        db = req.get("db_changes") or []
        real_ddl = is_real_sql(req.get("ddl"))
        if db:
            table([["表", "变更类型", "字段 / 索引", "说明"]] + [list(r) for r in db],
                  widths=[3.6, 3.2, 5.0, 4.4])
        if real_ddl:
            code_block(req["ddl"], lang="sql")
        if not db and not real_ddl:
            para("本需求无数据库变更。", SLATE)
        para(req.get("rollback"))

    # ---------- header / footer ----------
    sec.different_first_page_header_footer = True

    def footer(fp):
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER; fp.text = ""
        fr(fp.add_run("%s · 实现方案　|　第 " % title), SZ_CAP, False, SLATE)
        run = fp.add_run(); fr(run, SZ_CAP, False, SLATE)
        a = OxmlElement("w:fldChar"); a.set(qn("w:fldCharType"), "begin")
        b = OxmlElement("w:instrText"); b.set(qn("xml:space"), "preserve"); b.text = "PAGE"
        c = OxmlElement("w:fldChar"); c.set(qn("w:fldCharType"), "end")
        run._r.append(a); run._r.append(b); run._r.append(c)
        fr(fp.add_run(" 页"), SZ_CAP, False, SLATE)

    footer(sec.footer.paragraphs[0])
    footer(sec.first_page_footer.paragraphs[0])
    hp = sec.header.paragraphs[0]; hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    fr(hp.add_run("%s · 实现方案" % title), SZ_CAP, False, SLATE)
    pborders(hp, bottom=(4, BORDER))

    doc.save(out_path)
    return out_path


def main():
    if len(sys.argv) < 3:
        print("usage: build_docx.py proposal.json output.docx")
        sys.exit(2)
    spec_path, out_path = sys.argv[1], sys.argv[2]
    with open(spec_path, "r", encoding="utf-8") as f:
        spec = json.load(f)
    # resolve relative svg paths against the spec's directory
    base = os.path.dirname(os.path.abspath(spec_path))
    for req in spec.get("requirements", []):
        for key in ("flow_svg", "dataflow_svg"):
            if req.get(key) and not os.path.isabs(req[key]):
                req[key] = os.path.join(base, req[key])
    build(spec, out_path)
    print("saved:", out_path, os.path.getsize(out_path), "bytes")


if __name__ == "__main__":
    main()
