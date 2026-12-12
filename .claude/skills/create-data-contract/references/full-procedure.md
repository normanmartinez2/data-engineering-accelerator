---
name: create-data-contract
description: Create a dataset contract. Use for matching repository tasks.
---
# Create a dataset contract

1. Read CLAUDE.md and relevant scoped instructions.
2. Define owner, classification, keys, types, nullability, quality and schema evolution. Align manifest, schema, transformations and tests.
3. Run applicable tests and metadata checks.
4. Return changed files, results, risks and pending approvals.

## v0.2 workpack integration
Read `docs/agentic/agentic-sdlc-playbook.md`, `docs/agentic/artifact-catalog.md` and the active `docs/project/increments/<INC-ID>/` workpack. For a real project, use approved requirement/story/rule IDs and approved design; do not treat the sample as a requirement. Design-only contract drafts may be created in G2; implementation edits require G3 approval and an explicitly authorized story. Map results to `evidence.yaml`; report blocked or skipped checks accurately. Do not change human gate decisions.

## v0.3 integration
In G2 consider data-profiling findings, not as approved contracts. Link DS records to UC where applicable.


## v0.5 platform boundary
Read `config/project-profile.yaml`, the active profile README and `docs/standards/platform-boundaries.md`. In a factory, initialize a project before provider work. In a project run `python -m scripts.profile skills --gate G4` (actual gate as applicable). Preserve provider-neutral business specifications. Use only selected-profile assets and skills; no fallback. Starter profiles allow reviewed engineering implementation/local checks but not cloud deployment until real definitions and evidence are approved. Do not install external skills or self-approve.
