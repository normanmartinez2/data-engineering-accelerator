---
name: kb-status
description: Report knowledge sources, record counts, conflicts and pending review when asked about the KB; read-only.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# kb-status

Read CLAUDE.md and [full procedure](references/full-procedure.md).

Run `python -m scripts.project_kb status`. Summarize counts and next human actions. Do not print entire source content.

Never approve gates, run human-only KB commands, bypass the guard, or publish client content.
