---
name: analyze-dependencies
description: Analyze story dependency graph and identify blockers and parallel work.
---
# Analyze Dependencies

**Role / stage:** **Owner role:** `delivery-planner`. **Stage:** G3.

**Inputs:** stories.yaml; gaps.yaml; architecture-review.md.

## Execute
1. Check dangling/self dependencies and cycles; identify external prerequisites and path conflicts; propose dependency changes and parallel batches with disjoint files. Distinguish hard dependencies from sequencing preferences. Escalate unresolved cycles.
2. Check: Acyclic graph; blocked prerequisites visible; parallel work cannot silently share writable files.

**Outputs / checks:** Write or update the following in the active workpack (default `docs/project/increments/<INC-ID>/`): dependencies.md; updates to stories.yaml. Use `docs/agentic/templates/` and `docs/agentic/artifact-catalog.md` as contracts. Preserve IDs and existing human decisions.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence).
