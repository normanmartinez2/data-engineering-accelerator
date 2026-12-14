---
name: kb-search
description: Find confirmed decisions, requirements, facts or risks in project knowledge with source references; candidates only when explicitly requested.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# kb-search

Read CLAUDE.md and [full procedure](references/full-procedure.md).

Run `python -m scripts.project_kb search --query "<terms>"` with optional `--include-candidates`. Explain record status and quote source IDs/line ranges; never present candidates as approved scope.

Never approve gates, run human-only KB commands, bypass the guard, or publish client content.
