# writing-implementation-proposals

A cross-runtime **agent skill** that turns an interactive Q&A into a polished, client-facing
implementation proposal (实现方案) — one chapter per requirement, with business-flow and
data-flow diagrams, exported as a styled, print-friendly Word document (and optional Markdown).

It asks what each requirement is and how many person-days you quoted, researches the actual
codebase / prior memory, drafts the solution at a depth that matches the quoted workload,
checks with you on anything unclear, then loops to the next requirement until you're done.

## What's inside

```
writing-implementation-proposals/
├── SKILL.md                     # the skill (workflow + triggers)
├── reference/
│   ├── workflow.md              # the interactive loop in detail
│   ├── design-system.md         # fonts, colors, diagram rules, 人天→深度 heuristic
│   └── docx-generation.md       # deps, JSON schema, build commands
├── assets/
│   ├── flow-example.svg         # business-flow diagram template
│   └── dataflow-example.svg     # data-flow diagram template
├── templates/
│   ├── proposal.schema.json     # input spec for the builder
│   └── sample-proposal.json     # worked example (run it to see output)
└── scripts/
    ├── build_docx.py            # proposal.json -> styled .docx
    ├── render_svg.py            # cross-platform SVG -> PNG
    ├── read_docx.py             # existing .docx -> Markdown (+ extract images) for re-authoring
    └── requirements.txt         # python-docx
```

## Install (Claude Code · Codex · opencode)

This folder is the single source of truth. Run the installer to link it into each runtime's
skills directory:

```bash
bash install.sh
```

It symlinks this folder into:

| Runtime | Skills directory |
| :--- | :--- |
| Claude Code | `~/.claude/skills/` |
| Codex / Copilot CLI / Gemini CLI | `~/.agents/skills/` (cross-runtime alias) |
| opencode | `~/.config/opencode/skill/` |

Restart the agent afterward. You can also link a single project only, e.g. `ln -s "$PWD" /path/to/repo/.claude/skills/`.

> Path conventions vary by version — if a runtime doesn't pick it up, check its docs for the
> skills directory and symlink this folder there.

## Dependencies

```bash
pip3 install -r scripts/requirements.txt   # python-docx
```

Plus one SVG renderer for diagram embedding — `rsvg-convert`, `inkscape`, macOS `qlmanage`
(built in), or `cairosvg`. See `reference/docx-generation.md`.

## Quick test

```bash
python3 scripts/build_docx.py templates/sample-proposal.json /tmp/sample.docx
```

## Use it

Just ask your agent, e.g. "写一个给客户的实现方案，我报了 5 人天" — the skill triggers and
drives the rest.

**From an existing document:** "把这份实现文档重写成给客户的方案" (point it at a `.docx`/`.md`/`.pdf`).
It reads the source (`scripts/read_docx.py` for Word), re-authors the content into the house
structure, and **redraws** the diagrams in the house style — it doesn't copy text or reuse old images.
