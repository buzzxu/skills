# Interactive Workflow — details

The loop in SKILL.md, expanded. Keep it conversational; one requirement at a time.

## 0. Kickoff
When triggered, greet briefly and ask for the **first** requirement and its quoted person-days. Do not start writing before you have both.

> 「我们一个一个需求来。第一个需求是什么？你给客户报了几天工作量（人天）？」

**If the user has an existing document** (实现文档/设计文档), ingest it instead of starting blank — see SKILL.md § "Starting from an existing document". Read it (`.docx` via `scripts/read_docx.py`, `.md`/`.txt`/`.pdf` directly), extract the per-requirement facts, then still ask the **person-days** (the source rarely states them) and **re-author** the content + **redraw** diagrams in the house style — never paste old text or reuse old images.

## 1. Research (ground every claim)
Before drafting, build an accurate picture:

- **Memory / context:** prior conversations, project notes, anything the user told you earlier this session.
- **Codebase:** locate the real modules/services/controllers, API routes, and tables this requirement touches.
  - If the runtime exposes codebase/graph search tools, use them.
  - Otherwise: grep for entities, read the relevant files, inspect existing DDL.
- Note the **real** names (tables, columns, endpoints) so the proposal is concrete, not generic.

If the repo is unrelated to the requirement (e.g. you're in a different project), say so and ask the user where the relevant code lives or proceed from their description + memory.

## 2. Draft the chapter
Write the six sections, depth scaled to person-days (design-system.md § 人天→深度):

1. **需求说明** — background, goal, roles, expected/acceptance outcome (no separate in/out-scope section).
2. **业务实现** — overall approach, key decisions (table), detailed implementation, edge cases.
3. **业务流程图** — author an SVG (see design-system.md).
4. **数据流图** — author an SVG.
5. **接口变更** — new/changed APIs with method, path, request params, response example.
6. **数据库变更** — affected tables, change type, and the DDL/backfill SQL.

## 3. Confirm unknowns (don't guess)
Whenever you're unsure of a real fact — exact table/column name, an API contract, a business rule, whether something already exists — **ask the user**. A wrong concrete detail is worse than a question. Batch related questions to save round-trips.

## 4. Close the requirement, ask for the next
After the chapter is drafted and confirmed:

> 「这个需求的方案写好了，还有新的需求吗？有的话告诉我是什么、报了几天；没有的话我就生成文档了。」

- **More:** repeat from step 1; append a new chapter (`需求二`, `需求三`, …). Diagram + table IDs are namespaced per requirement (`D2.1`, `A2.1`, `T2.1`).
- **Done:** proceed to generation.

## 5. Accumulate state
Keep a running proposal spec (see templates/proposal.schema.json) — append one `requirements[]` entry per confirmed requirement, with the SVG paths you created. This is the single input to the builder.

## 6. Generate & deliver
Run the builder (docx-generation.md) to emit the `.docx`. If the user also wants Markdown, mirror the same sections in a `.md` and embed the SVGs with `![](path.svg)`. Show the output path and a short summary; offer one more round of tweaks.
