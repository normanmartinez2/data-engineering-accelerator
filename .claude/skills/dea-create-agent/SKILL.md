---
name: dea-create-agent
description: RC9 governed create-agent workflow.
disable-model-invocation: true
---
# dea-create-agent

Read CLAUDE.md and [full procedure](references/full-procedure.md).

Draft Markdown under INTERNAL project `extensions/`, name `local-<slug>`, frontmatter name and description only. Human reviews entire content. From outer independent terminal: `python -m scripts.instance extension --kind agents --name <local-name> --source <absolute-child-proposal-path>`; repeat with exact `--confirm-plan`. Restart same outer Code root. Registered agent has fixed Read/Glob/Grep only. No edits to native .claude; standalone legacy uses `scripts.workspace extension --project ...`. See docs/agentic/self-contained-instance-guide.md.
