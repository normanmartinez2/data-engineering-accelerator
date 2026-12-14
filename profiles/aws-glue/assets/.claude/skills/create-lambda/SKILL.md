---
name: create-lambda
description: Create an auxiliary AWS Lambda for the aws-glue profile only.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# Create an auxiliary AWS Lambda

**Role / stage:** data-engineer · G4 · aws-glue

**Inputs:** Approved event contract, function purpose, IAM and error policy.

## Execute
1. Validate input and event schema, use explicit timeout/error handling, idempotency and safe logs. Keep provider clients at adapter boundary; mock AWS calls in tests.
2. Match handler/module, package manifest and Terraform config; test invalid event and duplicate delivery.

**Outputs / checks:** Lambda handler, tests and packaging evidence; no cloud writes.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence).
