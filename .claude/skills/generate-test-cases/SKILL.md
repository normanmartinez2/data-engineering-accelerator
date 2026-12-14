---
name: generate-test-cases
description: Design independent tests from requirements and data transformation specifications.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# Generate Test Cases

**Role / stage:** **Owner role:** `qa-engineer`. **Stage:** G2/G3.

**Inputs:** requirements.yaml; rules.yaml; datasets.yaml; mappings.yaml; pipeline specs.

## Execute
1. Assign TC IDs and link requirement/rule IDs. Define test level, synthetic input, expected output, pass conditions and negative/boundary/replay/reconciliation cases. Mark status planned, never passed without run evidence. Include security and operational checks where relevant.
2. Check: Each approved requirement and rule has planned validation; expectations independent of implementation; evidence required to claim pass.

**Outputs / checks:** Write or update the following in the active workpack (default `docs/project/increments/<INC-ID>/`): test-cases.yaml. Use `docs/agentic/templates/` and `docs/agentic/artifact-catalog.md` as contracts. Preserve IDs and existing human decisions.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence).
