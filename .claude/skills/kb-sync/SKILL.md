---
name: kb-sync
description: Prepare synchronization of an approved narrative patch; human applies it.
disable-model-invocation: true
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# kb-sync

Read CLAUDE.md and [full procedure](references/full-procedure.md).

Show `python -m scripts.project_kb change --id <CHG-ID>` and verify it is approved. Human runs `python -m scripts.project_kb sync --id <CHG-ID>` outside Claude, reviews diff, revisits affected gates and records `acknowledge`. Never run those commands from Claude or alter approvals.

Never approve gates, run human-only KB commands, bypass the guard, or publish client content.
