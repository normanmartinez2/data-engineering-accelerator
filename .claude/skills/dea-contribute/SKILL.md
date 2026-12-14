---
name: dea-contribute
description: RC9 governed contribute workflow.
disable-model-invocation: true
---
# dea-contribute

Read CLAUDE.md and [full procedure](references/full-procedure.md).

Draft a sanitized generic contribution under INTERNAL project `extensions/`; never transfer client data, identifiers, private KB or source. Human reviews for confidentiality, manually transfers approved content to separate official product checkout and publishes a reviewed release. For a local-only body change to an existing common agent or skill, prepare reviewed Markdown and a JSON mapping under extensions/; human uses `python -m scripts.instance maintenance --proposal <absolute-json>` with preview and exact confirmation in independent terminal. Native frontmatter and security must stay identical. No scripts/policy edits or publishing. See docs/agentic/self-contained-instance-guide.md.
