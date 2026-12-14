---
name: kb-context
description: Retrieve bounded relevant knowledge before architecture, gate or story work; distinguish confirmed from candidate and disputed.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# kb-context

Read CLAUDE.md and [full procedure](references/full-procedure.md).

Run `python -m scripts.project_kb context --gate <G0–G6 or discovery> --increment <actual INC-ID or global> --query "<task terms>"`. Separate confirmed from candidate/disputed and surface blockers. Story ID is a context label, not a relevance guarantee; use targeted query and actual story requirements.

Never approve gates, run human-only KB commands, bypass the guard, or publish client content.
