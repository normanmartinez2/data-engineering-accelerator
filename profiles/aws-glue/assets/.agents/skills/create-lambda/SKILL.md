---
name: create-lambda
description: Create an auxiliary AWS Lambda for the aws-glue profile only.
---
# Create an auxiliary AWS Lambda

1. Read AGENTS.md and relevant scoped instructions.
2. Define event and response contracts, minimum IAM, timeouts, error behavior, unit tests and packaging. Never log PII. Do not deploy.
3. Run applicable tests and metadata checks.
4. Return changed files, results, risks and pending approvals.

## v0.2 workpack integration
Read `docs/agentic/agentic-sdlc-playbook.md`, `docs/agentic/artifact-catalog.md` and the active `docs/project/` workpack. For a real project, use approved requirement/story/rule IDs and approved design; do not treat the sample as a requirement. Design-only contract drafts may be created in G2; implementation edits require G3 approval and an explicitly authorized story. Map results to `evidence.yaml`; report blocked or skipped checks accurately. Do not change human gate decisions.

## v0.4 — AWS Glue profile only
This is not a common skill. Before invoking, verify `python -m scripts.profile validate --expect aws-glue`. Only use for an approved story and active AWS Glue profile. If the selected profile differs, stop, record the missing provider-specific implementation; never generate AWS code for Azure. See `profiles/aws-glue/README.md`.
