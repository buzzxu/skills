#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extract a .docx into Markdown-ish text (+ optional embedded images) so an agent
can read an existing implementation document and re-author it.

Usage:
  python3 read_docx.py input.docx                 # print text + tables to stdout
  python3 read_docx.py input.docx --images OUT    # also dump embedded images to OUT/

Notes:
- Preserves document order of paragraphs and tables.
- Heading styles (Heading 1/2/3, Title) become Markdown #/##/###.
- Diagrams in the source are usually raster images — they are dumped (with --images)
  so a vision-capable agent can look at them, but you should REDRAW diagrams fresh in
  the house style (see reference/design-system.md), not reuse the old picture.
"""
import os
import sys

from docx import Document
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph


def iter_blocks(doc):
    for child in doc.element.body.iterchildren():
        if child.tag == qn("w:p"):
            yield Paragraph(child, doc)
        elif child.tag == qn("w:tbl"):
            yield Table(child, doc)


def heading_level(p):
    name = (p.style.name or "").lower() if p.style else ""
    if name.startswith("heading"):
        digits = "".join(ch for ch in name if ch.isdigit())
        return int(digits) if digits else 1
    if name == "title":
        return 1
    return 0


def para_md(p):
    text = p.text.strip()
    has_img = any(r._element.findall(".//" + qn("w:drawing")) or
                  r._element.findall(".//" + qn("w:pict")) for r in p.runs)
    lvl = heading_level(p)
    if lvl:
        return ("#" * min(lvl, 6) + " " + text) if text else ""
    if has_img and not text:
        return "[图片 / 图形]"
    return text


def table_md(t):
    rows = []
    for row in t.rows:
        cells = [c.text.replace("\n", " ").replace("|", "\\|").strip() for c in row.cells]
        rows.append("| " + " | ".join(cells) + " |")
    if not rows:
        return ""
    out = [rows[0], "| " + " | ".join(["---"] * len(t.columns)) + " |"] + rows[1:]
    return "\n".join(out)


def dump_images(doc, outdir):
    os.makedirs(outdir, exist_ok=True)
    n = 0
    for rel in doc.part.rels.values():
        if "image" in rel.reltype:
            blob = rel.target_part.blob
            ext = os.path.splitext(rel.target_part.partname)[1] or ".png"
            n += 1
            path = os.path.join(outdir, "image%d%s" % (n, ext))
            with open(path, "wb") as f:
                f.write(blob)
    return n


def main():
    if len(sys.argv) < 2:
        print("usage: read_docx.py input.docx [--images OUTDIR]")
        sys.exit(2)
    doc = Document(sys.argv[1])
    out = []
    for block in iter_blocks(doc):
        if isinstance(block, Paragraph):
            md = para_md(block)
            if md:
                out.append(md)
        else:
            md = table_md(block)
            if md:
                out.append(md)
    print("\n\n".join(out))
    if "--images" in sys.argv:
        outdir = sys.argv[sys.argv.index("--images") + 1]
        n = dump_images(doc, outdir)
        sys.stderr.write("\n[dumped %d image(s) to %s]\n" % (n, outdir))


if __name__ == "__main__":
    main()
