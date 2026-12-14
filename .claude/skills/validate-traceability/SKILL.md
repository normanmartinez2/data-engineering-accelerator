---
name: validate-traceability
description: Check structured references, requirements coverage and gate readiness.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# Validate Traceability

**Role / stage:** **Owner role:** `qa-engineer`. **Stage:** G1–G5.

**Inputs:** project workpack YAML and gate ledger.

## Execute
1. Run python -m scripts.validate_agentic --project docs/project/increments/<INC-ID> (use actual workpack path). For a specific gate add --gate G0/G1/G2/G3/G4/G5/G6. Review human evidence, source locators, mappings, coverage and scope manually. Report failures and blockers; do not fabricate links to satisfy checks.
2. Check: No dangling references or missing coverage for requested gate; semantic review remains mandatory; no self-approval.

**Outputs / checks:** Write or update the following in the active workpack (default `docs/project/increments/<INC-ID>/`): traceability-report.md. Use `docs/agentic/templates/` and `docs/agentic/artifact-catalog.md` as contracts. Preserve IDs and existing human decisions.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence).
