---
name: writing-implementation-proposals
description: Use when the user wants a client-facing implementation / requirement / technical proposal (实现方案 / 需求方案 / 技术方案 / 给客户出方案), or mentions having quoted a workload in person-days (人天 / 工作量) and needs a matching document, or wants to convert / restyle an existing implementation or design document into a proposal. Applies for one or many bundled requirements, output as styled Word/Markdown with diagrams.
---

# Writing Implementation Proposals

## Overview
Produce a polished, print-friendly client proposal where **each requirement is its own chapter** with six sections: 需求说明 · 业务实现 · 业务流程图 · 数据流图 · 接口变更 · 数据库变更. Ground every claim in the **actual codebase or prior memory**, and scale documented depth to the **quoted person-days** so the proposal visibly matches the effort billed.

**Core principle:** Run this as an interactive loop — ask, research, draft, **self-review every draft against the anti-AI-slop checklist (mandatory)**, confirm unknowns, then ask for the next requirement — and only emit the final document when the user confirms there are no more requirements.

## When to use
- User says: 写实现方案 / 需求方案 / 技术方案 / 给客户的方案, or "我报了 N 人天，要出个方案".
- One requirement, or several bundled into one deliverable.
- Output wanted as Word (.docx) and/or Markdown, with flow + data-flow diagrams.

Not for: internal design docs with no client/workload framing, or pure code edits.

## Workflow — do NOT skip the questions

1. **Ask first**, one requirement at a time:
   - 「这个需求是什么？」(what it is, the goal, who uses it)
   - 「这个需求你给客户报了几天工作量（人天）？」
2. **Research before writing.** Ground the solution in reality, never guess architecture:
   - Prior memory / past conversations / project notes for context.
   - The actual code — search for the modules, services, APIs, and tables involved (use the runtime's codebase tools if present; otherwise grep + read).
3. **Draft the requirement chapter** (all six sections). **Match depth to the quoted 人天** so the documented scope visibly justifies the days — see [reference/design-system.md](reference/design-system.md) § 人天→深度. Expand *real* breadth (sub-modules, edge cases, compatibility, data migration, testing, rollout, monitoring) and add granular tables + both diagrams. Never invent features that won't be built. **Write like the engineer who built it — no AI slop:** terms must be real code/table/endpoint names, diagram end nodes must be a concrete outcome (`发货完成`, not `履约完成 / 完成 / 闭环`), prefer numbers/fields over adjectives. Banned words & self-check: [reference/design-system.md](reference/design-system.md) § 避免 AI 味.
4. **Make both diagrams** (业务流程图 + 数据流图) as SVG, following the palette/shapes/legend in [reference/design-system.md](reference/design-system.md) and the look of `assets/*.svg`. Save one pair per requirement.
4b. **自审（必做，不可跳过）.** 起草完这个需求后，立刻对照 [reference/design-system.md](reference/design-system.md) § 自审清单**逐句重读**自己写的每一句（正文、bullet、表格单元格、图形 label）。命中任何红旗——电报式分号/箭头堆叠、「X采用Y」模板句、大词、模板小标题、段落前缀、重复、抽象终点——就**当场改写成人话**，改完才继续。判定标准：这话你会不会这么跟同事讲；不会就改。
5. **Confirm unknowns.** Whenever a fact is unclear (real table name, API shape, exact business rule), STOP and ask the user instead of guessing.
6. **Ask for the next requirement:** 「这个需求的方案写好了，还有新的需求吗？」
   - Yes → return to step 1 and append another chapter.
   - No → go to step 7.
7. **生成前全篇自审（必做，不可跳过）.** 把全部需求的文案再整篇过一遍 § 自审清单，重点盯容易写成电报式压缩句的地方（rollback / 异常 / 数据库说明）。有一句不像人话就改，全部通过才进入生成。
8. **Generate the document.** Assemble a proposal JSON ([templates/proposal.schema.json](templates/proposal.schema.json)) and run the builder — see [reference/docx-generation.md](reference/docx-generation.md). Emit the `.docx` (and Markdown if asked), then show the result.

## Starting from an existing document
If the user already has an implementation/design doc, ingest it instead of starting blank — then **re-author**, don't copy:

1. **Read the source.** `.md`/`.txt` → read directly. `.docx` → `python3 scripts/read_docx.py SRC.docx` (dumps text + tables as Markdown; add `--images OUT` to extract embedded diagrams). `.pdf` → use the runtime's PDF reading.
2. **Extract the facts** per requirement: scope, approach, decisions, real APIs, real tables/SQL. Cross-check against the actual codebase where possible.
3. **Ask the person-days** for each requirement (the source rarely has them) — they set the rewrite depth.
4. **Re-author** into the six-section house structure (rephrase and restructure; fix gaps; scale depth to 人天). Do not paste the old text verbatim.
5. **Redraw the diagrams fresh** as SVG in the house style (design-system.md) — do not reuse the source's raster images. Extracted images are only for understanding the old logic (view them if the runtime has vision).
6. Continue the normal loop from step 5 (confirm unknowns) → ask for more → generate.

## Person-day scaling
The quoted 人天 decides how much depth to document. Heuristic table in [reference/design-system.md](reference/design-system.md) (§ 人天→深度). More days ⇒ more sub-tasks, edge cases, and diagrams surfaced — grounded in real work, never fabricated.

## Document generation
Deterministic styled output via bundled scripts (Python + `python-docx`). The agent authors the content and SVGs; the script assembles the Word file with the house style (light tables, red accents, embedded diagrams, page numbers). Dependencies, JSON schema, and commands: [reference/docx-generation.md](reference/docx-generation.md).

## Cross-runtime
Works in Claude Code, Codex, and opencode. Install paths and the install script: [README.md](README.md).
