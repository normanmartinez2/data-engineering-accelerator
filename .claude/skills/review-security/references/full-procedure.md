---
name: review-security
description: Review security without editing. Use for matching repository tasks.
---
# Review security without editing

1. Read CLAUDE.md and relevant scoped instructions.
2. Check active-profile identity trust/permissions, storage public access, encryption, secrets, PII, audit and CI approvals. For AWS include IAM, KMS and S3. For an Azure design review include Entra/RBAC, ADLS, Key Vault and Unity Catalog where applicable; no unsupported runtime claims. Return severity, evidence and fix.
3. Run applicable tests and metadata checks.
4. Return changed files, results, risks and pending approvals.

## v0.2 workpack integration
Read `docs/agentic/agentic-sdlc-playbook.md`, `docs/agentic/artifact-catalog.md` and the active `docs/project/increments/<INC-ID>/` workpack. For a real project, use approved requirement/story/rule IDs and approved design; do not treat the sample as a requirement. Design-only contract drafts may be created in G2; implementation edits require G3 approval and an explicitly authorized story. Map results to `evidence.yaml`; report blocked or skipped checks accurately. Do not change human gate decisions.


## v0.5 platform boundary
Read `config/project-profile.yaml`, the active profile README and `docs/standards/platform-boundaries.md`. In a factory, initialize a project before provider work. In a project run `python -m scripts.profile skills --gate G4` (actual gate as applicable). Preserve provider-neutral business specifications. Use only selected-profile assets and skills; no fallback. Starter profiles allow reviewed engineering implementation/local checks but not cloud deployment until real definitions and evidence are approved. Do not install external skills or self-approve.
