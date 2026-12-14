---
name: extract-business-rules
description: Extract and normalize transformation and business rules from evidence.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# Extract Business Rules

**Role / stage:** **Owner role:** `business-analyst`. **Stage:** G1.

**Inputs:** requirements.yaml; source documents.

## Execute
1. Assign BR IDs; link each to requirements; identify input fields, outputs, conditions, precedence, null handling, examples and edge cases. Keep unknown mappings or duplicate policies as TBD/gaps. Mark proposals draft; ask business owner to resolve conflicting rules.
2. Check: No conflicting approved rules without precedence; links resolve; each rule has observable expected behavior.

**Outputs / checks:** Write or update the following in the active workpack (default `docs/project/increments/<INC-ID>/`): rules.yaml. Use `docs/agentic/templates/` and `docs/agentic/artifact-catalog.md` as contracts. Preserve IDs and existing human decisions.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence).
