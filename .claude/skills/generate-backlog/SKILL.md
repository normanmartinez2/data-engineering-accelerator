---
name: generate-backlog
description: Convert approved design into vertical-slice epics and actionable stories.
---
# Generate Backlog

**Role / stage:** **Owner role:** `delivery-planner`. **Stage:** G3.

**Inputs:** G2 approved; requirements, rules, mappings, pipelines, test specs.

## Execute
1. Group stories into epics and prioritize end-to-end slices. Include requirement/rule/mapping/pipeline references, acceptance criteria, test IDs, dependency IDs, owner role and allowed paths. Include infrastructure, observability and security work. Keep readiness draft until gate checks.
2. Check: Each story has criteria and traceable test specs; no unrelated work; dependencies explicit.

**Outputs / checks:** Write or update the following in the active workpack (default `docs/project/increments/<INC-ID>/`): stories.yaml; backlog.md. Use `docs/agentic/templates/` and `docs/agentic/artifact-catalog.md` as contracts. Preserve IDs and existing human decisions.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence).
