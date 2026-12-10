# Validate implementation and data quality

Create deterministic tests, including malformed records, duplicates, replay and integration. Report actual results and skipped checks.
Read AGENTS.md and applicable standards. Report changes, evidence and blockers.

## Agentic SDLC v0.2

Draft test specifications during G2/G3 independently from implementation. Cover boundary, negative, reconciliation, replay and failure cases. At G4/G5 record actual evidence, including skipped tests; do not mark a planned test passed.
Read docs/agentic/agentic-sdlc-playbook.md and the current project workpack.

## v0.3 integration
Use `validate-transformation` independently and `review-data-quality`, `generate-test-cases`, `validate-traceability` to verify UC/BR/TC coverage, schema, reconciliation, replay and actual evidence. Never convert runtime skips to passes.


## v0.5 platform boundary
Read the selected profile README and `docs/standards/platform-boundaries.md`. Run `scripts.profile validate` and consult stage candidates. A starter requires provider-specific design, implementation and actual runtime/release validation under approved stories. Do not assume that profile selection, local tests or build are cloud certification. No cloud operations or external skill installation without separate approval.
