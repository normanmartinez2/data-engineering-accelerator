# v0.5.0 — Neutral project initialization

- Factory has no default cloud; explicit AWS/Azure and Glue/Native/Fabric/Databricks selection, interactive or CLI, safe export of selected profile.
- Physically isolated AWS assets and original reference artifacts; preserved prior documentation and tests with revised paths.
- Azure starters with profile-specific skills, runtime templates, draft plans and local metadata/build/demo adapters. No provisioned Azure or installed vendor skills.
- Generic role `cloud-infrastructure`, product identity, selected-only CI and End-to-End guide for both assistants.
- Actual evidence in `docs/agentic/validation-v0.5.md`.

# Changelog

## 0.4.0 — Cloud-agnostic engineering core
- Preserved the complete v0.3 tree, AWS infrastructure, Glue/Lambda, business logic, 27 skills and eight role IDs; incorporated the separately revised dual-assistant guide.
- Added explicit profile selector, core/technology descriptors, local static adapter dispatch, skill routing, negative tests and fail-closed checks for planned Azure Native/Azure Databricks.
- Extracted existing AWS local packaging, metadata and demo commands into the first adapter with compatibility entrypoints. AWS resources retain existing paths and artifact hashes.
- Common roles, skills and workflows now select profile-specific implementation; external Databricks candidate manifest is not installed or executable. No generator, Azure deployment or runtime certification.
- See `docs/agentic/validation-v0.4.md` and `docs/agentic/history/profile-evolution-inventory.json`.

## 0.3.0 — Advanced Data Engineering (reconstruction)
- Rebuilt from the supplied complete v0.2 ZIP, not the unavailable Claude v0.3 source. No baseline file removed; original guide and historical validation preserved.
- Added seven skills with Claude adapters, use-case catalog/validator, local and Spark profiling, notebook generator/example, reusable demo PySpark adapter, bundled Spark SQL, reconciliation and benchmark utilities.
- Updated role instructions, workpack workflow, traceability and gate checks; legacy workpacks remain readable. Added strict CI Spark checks, notebook execution, deterministic SQL packaging and PROD apply block pending governance improvements.
- Added single-repository preservation policy, documentation and tests. Runtime and IaC limitations: see validation report.

## 0.2.0 — Agentic SDLC foundation
20 canonical skills, eight agents, structured workpack, gates G0–G6, requirements/design/planning, structural validator. Original validation at `docs/agentic/validation-v0.2.md`.

## 0.1.0 — Engineering foundation
Terraform baseline, Medallion customer demo, Glue/Lambda, metadata, CI and initial skills. Original baseline results retained in `VALIDATION.md`.
