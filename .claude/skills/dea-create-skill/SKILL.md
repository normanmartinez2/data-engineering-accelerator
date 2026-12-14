---
name: dea-create-skill
description: RC9 governed create-skill workflow.
disable-model-invocation: true
---
# dea-create-skill

Read CLAUDE.md and [full procedure](references/full-procedure.md).

Draft Markdown under INTERNAL project `extensions/`, name `local-<slug>`, frontmatter name, description, `disable-model-invocation: true`. No executable hooks, MCP, permission overrides or secrets. Human reviews and uses `python -m scripts.instance extension --kind skills --name <local-name> --source <absolute-child-proposal-path>` at outer independent terminal, repeats with exact `--confirm-plan`. Restart same outer Code root. Standalone legacy uses `scripts.workspace extension --project ...`. See docs/agentic/self-contained-instance-guide.md.
