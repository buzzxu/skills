# skills

Agent skills by [@buzzxu](https://github.com/buzzxu), installable via [skills.sh](https://skills.sh).

## Install

```bash
npx skills add buzzxu/skills
```

This installs every skill in this repo for your AI agent (Claude Code, Cursor, Copilot, …).
Add `-g` / `--global` to install to your user directory instead of the current project.

## Skills

### [writing-implementation-proposals](skills/writing-implementation-proposals)

Turn an interactive Q&A into a polished, client-facing implementation proposal (实现方案) —
one chapter per requirement, with business-flow and data-flow diagrams, exported as a styled,
print-friendly Word document (and optional Markdown).

It asks what each requirement is and how many person-days you quoted, researches the actual
codebase / an existing doc, drafts the solution at a depth that matches the quoted workload,
**self-reviews the wording against a strict anti-AI-slop checklist**, checks with you on
anything unclear, then loops to the next requirement until you're done.

- Cross-runtime: Claude Code, Codex, opencode.
- Deterministic styled `.docx` builder (Python + `python-docx`) + cross-platform SVG→PNG renderer.
- Can also ingest an existing `.docx`/`.md`/`.pdf` and re-author it into the house style.

Dependencies (for the docx builder): `pip3 install python-docx` and any one SVG renderer
(`rsvg-convert` / `inkscape` / macOS `qlmanage` / `cairosvg`). See the skill's
[docx-generation.md](skills/writing-implementation-proposals/reference/docx-generation.md).

## License

MIT
