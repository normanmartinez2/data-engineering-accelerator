---
name: generate-test-cases
description: Design independent tests from requirements and data transformation specifications.
---
# Generate Test Cases

**Role / stage:** **Owner role:** `qa-engineer`. **Stage:** G2/G3.

**Inputs:** requirements.yaml; rules.yaml; datasets.yaml; mappings.yaml; pipeline specs.

## Execute
1. Assign TC IDs and link requirement/rule IDs. Define test level, synthetic input, expected output, pass conditions and negative/boundary/replay/reconciliation cases. Mark status planned, never passed without run evidence. Include security and operational checks where relevant.
2. Check: Each approved requirement and rule has planned validation; expectations independent of implementation; evidence required to claim pass.

**Outputs / checks:** Write or update the following in the active workpack (default `docs/project/increments/<INC-ID>/`): test-cases.yaml. Use `docs/agentic/templates/` and `docs/agentic/artifact-catalog.md` as contracts. Preserve IDs and existing human decisions.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence).
