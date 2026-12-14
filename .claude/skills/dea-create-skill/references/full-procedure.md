# Procedure — dea-create-skill

Draft Markdown under INTERNAL project `extensions/`, name `local-<slug>`, frontmatter name, description, `disable-model-invocation: true`. No executable hooks, MCP, permission overrides or secrets. Human reviews and uses `python -m scripts.instance extension --kind skills --name <local-name> --source <absolute-child-proposal-path>` at outer independent terminal, repeats with exact `--confirm-plan`. Restart same outer Code root. Standalone legacy uses `scripts.workspace extension --project ...`. See docs/agentic/self-contained-instance-guide.md.
