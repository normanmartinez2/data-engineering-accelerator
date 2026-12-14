---
name: dea-start
description: Resume work, recover the current project context and suggest next bounded step when asked to continue; read-only.
---
# dea-start

Read CLAUDE.md and [full procedure](references/full-procedure.md).

Run `python -m scripts.instance start` from the opened root. In bound mode report exact internal `project_path`, profile, metadata/KB counts, increment/story IDs and recorded gates; pass the path to every agent. Use child-prefixed file paths and the instance runner. In standalone mode report original metadata. Do not load private ledger or approve gates, run tests, ingest, rebuild or execute automatically. Ask for actual scope. In uninitialized instance offer `/dea-init`. See docs/agentic/self-contained-instance-guide.md.
