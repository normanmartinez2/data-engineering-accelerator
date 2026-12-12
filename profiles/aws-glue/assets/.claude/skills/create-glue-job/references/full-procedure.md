---
name: create-glue-job
description: Create or update a Glue PySpark job for the aws-glue profile only.
---
# Create or update a Glue PySpark job

1. Read CLAUDE.md and relevant scoped instructions.
2. Read the contract and manifest. Separate AWS I/O from transformations; use explicit schemas. Implement quality/replay behavior, tests and metadata; package and validate. Do not deploy.
3. Run applicable tests and metadata checks.
4. Return changed files, results, risks and pending approvals.

## v0.2 workpack integration
Read `docs/agentic/agentic-sdlc-playbook.md`, `docs/agentic/artifact-catalog.md` and the active `docs/project/` workpack. For a real project, use approved requirement/story/rule IDs and approved design; do not treat the sample as a requirement. Design-only contract drafts may be created in G2; implementation edits require G3 approval and an explicitly authorized story. Map results to `evidence.yaml`; report blocked or skipped checks accurately. Do not change human gate decisions.

## v0.3 integration
Use create-pyspark-transformation or create-sql-transformation for reusable logic; this skill integrates runtime/IO, not duplicate logic. Ensure SQL bundle is rebuilt and deployed in the Python zip. Require validate-transformation and actual integration evidence.

## v0.4 — AWS Glue profile only
This is not a common skill. Before invoking, verify `python -m scripts.profile validate --expect aws-glue`. Only use for an approved story and active AWS Glue profile. If the selected profile differs, stop, record the missing provider-specific implementation; never generate AWS code for Azure. See `profiles/aws-glue/README.md`.
