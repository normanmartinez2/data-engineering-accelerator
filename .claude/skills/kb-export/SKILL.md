---
name: kb-export
description: Prepare an authorized export of confirmed knowledge; human executes it.
disable-model-invocation: true
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# kb-export

Read CLAUDE.md and [full procedure](references/full-procedure.md).

Explain that `python -m scripts.project_kb export --authorized` emits private JSON to stdout. Human alone may run it and direct output to an approved protected destination. No raw source files, automatic upload or Git commit. Exported evidence quotes may contain confidential text.

Never approve gates, run human-only KB commands, bypass the guard, or publish client content.
