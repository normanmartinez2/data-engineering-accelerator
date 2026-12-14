---
name: dea-update
description: RC9 governed update workflow.
disable-model-invocation: true
---
# dea-update

Read CLAUDE.md and [full procedure](references/full-procedure.md).

Show current pin/drift. Human obtains separately extracted newer reviewed release. From independent terminal at the CURRENT outer root run `python -m scripts.instance update --release <absolute-new-release-root>`; review preview, backup and repeat with `--confirm-plan <actual-hash>`. Reconcile local maintenance first. No automatic migration or gate approval. Revalidate affected gates, DEV, CI and dependencies; restart same outer Code directory. Standalone legacy uses `scripts.workspace update` from newer release. See docs/agentic/self-contained-instance-guide.md.
