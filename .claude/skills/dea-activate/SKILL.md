---
name: dea-activate
description: RC9 governed activate workflow.
disable-model-invocation: true
---
# dea-activate

Read CLAUDE.md and [full procedure](references/full-procedure.md).

Check reviewed Inception with `python -m scripts.instance run scripts.inception check` in bound mode. Give the human `python -m scripts.instance activate` from independent terminal at the OUTER instance root; review preview and repeat with `--confirm-plan <actual-hash>`. Do not execute from Claude. Restart Code at SAME outer root after activation; no gates approved. Standalone legacy: `scripts.workspace activate --project <absolute-project-path>` from exact separate release. See docs/agentic/self-contained-instance-guide.md.
