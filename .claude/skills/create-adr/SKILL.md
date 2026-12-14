---
name: create-adr
description: Record a proposed architectural decision and alternatives with traceability.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# Create Adr

**Role / stage:** **Owner role:** `data-architect`. **Stage:** G2.

**Inputs:** architecture-review.md; requirement references; alternatives.

## Execute
1. Select next unused ID. Document context, requirement IDs, options, evaluation, decision proposal, consequences, tradeoffs, security, cost and migration impacts. State decision owner and unresolved conditions. Never change accepted status without human decision evidence.
2. Check: Proposed unless authorized; accepted ADR supersession explicit; links and alternatives recorded.

**Outputs / checks:** Write or update the following in the active workpack (default `docs/project/increments/<INC-ID>/`): adr/ADR-NNN-title.md. Use `docs/agentic/templates/` and `docs/agentic/artifact-catalog.md` as contracts. Preserve IDs and existing human decisions.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence).
