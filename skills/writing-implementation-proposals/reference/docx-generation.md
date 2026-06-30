# Generating the .docx

The agent authors content + SVGs; a Python script assembles the styled Word file deterministically.

## Dependencies

- **Python 3** with **python-docx**: `pip3 install -r scripts/requirements.txt`
- **An SVG renderer** (for embedding diagrams). Any ONE of:
  - `rsvg-convert` (librsvg) — best CJK + shadows. `brew install librsvg` / `apt install librsvg2-bin`
  - `inkscape`
  - macOS `qlmanage` (built in — works out of the box)
  - `cairosvg` (`pip3 install cairosvg`) — weakest CJK, last resort
  - `scripts/render_svg.py` auto-detects whichever is available.

## Steps

1. **Author SVGs** for each requirement (business flow + data flow), following `reference/design-system.md`. Save them, e.g. `work/req1-flow.svg`, `work/req1-dataflow.svg`. Start from `assets/*.svg` and edit labels/nodes.
2. **Build the spec JSON** — one object with `title` and a `requirements[]` array. Schema: `templates/proposal.schema.json`. Worked example: `templates/sample-proposal.json`. Point each requirement's `flow_svg` / `dataflow_svg` at the SVGs you made (relative paths resolve against the JSON file's directory; `null` → a dashed placeholder box).
3. **Run the builder:**
   ```bash
   python3 scripts/build_docx.py path/to/proposal.json path/to/output.docx
   ```
4. **Verify** before claiming done:
   ```bash
   python3 -c "from docx import Document; d=Document('output.docx'); print(len(d.paragraphs),'paras',len(d.tables),'tables',len(d.inline_shapes),'images')"
   ```
   On macOS you can eyeball page 1: `qlmanage -t -s 1500 -o . output.docx`.

## What the builder produces

- Title page (just `{title} · 实现方案` with an ink rule — minimal by request).
- One chapter per requirement: red chapter heading, then `N.1 需求说明` … `N.6 数据库变更`.
- Light-gray table headers with a thin red top line; subtle zebra; **no 序号 column**; light code/SQL boxes with `SQL`/`JSON` labels (SQL block only when real DDL/DML); 兼容性/边界/回滚 rendered as **bold-label standard paragraphs** (no tinted callout boxes — print-friendly); embedded 2× PNG diagrams (or dashed placeholders); running header (suppressed on page 1) + footer page numbers.

## Markdown output (optional)

If the user also wants `.md`, mirror the same section structure and embed SVGs directly:

```markdown
# {方案名称} · 实现方案

---

# 需求一 · {名称}

## 1.1 需求说明
...
## 1.3 业务流程图
![业务流程图](work/req1-flow.svg)
...
```

Markdown renders the SVGs natively (GitHub, VS Code). The `.docx` is the print/client artifact.

## Customization

- **Rebrand color:** change the palette constants at the top of `scripts/build_docx.py` and the accent in your SVGs.
- **Font:** set `"font"` / `"mono_font"` in the spec (e.g. `"font": "PingFang SC"`).
- The builder never fabricates content — it only renders what's in the JSON.
