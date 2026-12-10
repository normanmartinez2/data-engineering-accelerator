# Validation report — v0.4.0 Cloud-Agnostic Core

**Date:** 2026-12-10. **Basis:** supplied complete `aws-datalake-accelerator-v0.3-full.zip` (299 paths), plus the separately revised multiasst `end-to-end-delivery-guide.md`; original v0.2 (229 paths) checked for preservation. No access to the user's Windows filesystem. No deployment, network SDK calls, GitHub pushes, external skill installation, or resource provisioning.

## Executed results

| Check | Result |
|---|---|
| Original v0.3 baseline pytest (before modifications) | 51 passed, 6 skipped, 0 failed |
| v0.4 complete pytest, `python -m pytest -q -ra` | **81 passed, 6 skipped, 0 failed** (30 additional tests) |
| `python -m scripts.profile validate --expect aws-glue` | Passed structural checks, `runtime_certified: false` |
| `python -m scripts.profile list`, `show --profile azure-databricks`, `skills --gate G4` | Actual local outputs verified; advisory routing only |
| `python -m scripts.profile run validate-metadata` | Passed AWS demo metadata checks |
| `python -m scripts.validate_agentic --project docs/project` | Passed structure only; no approved gates |
| `python -m scripts.validate_agentic --project docs/agentic/examples/synthetic-workpack` | Passed structure with legacy UC warning |
| `python -m scripts.validate_agentic --project docs/agentic/examples/synthetic-uc001` | Passed structure, no approvals |
| `python -m scripts.build_sql_bundle --check` | Passed |
| `python -m scripts.profile run build` | Passed; byte-identical deployment artifacts vs v0.3 |
| Legacy commands and profile dispatch | Tested equivalence, planned profile/unknown/invalid config rejection |
| Negative profile validation | Passed: missing paths, missing skills, path traversal, duplicate YAML keys, unknown selector, planned activation, injected actions, core workflow contamination, external skill state; G0–G2 design-only routing, G3–G6 blocked |
| Shared logic imports | AST check no direct cloud SDK imports in tested modules; not a security sandbox |
| CI/release guard | Static checks: expected profile validation before AWS credential configuration, strict Spark requirement and PROD apply block preserved |
| Python/YAML/JSON/TOML/notebook syntax | Parsed; notebook structure tested, cells not executed |
| `REQUIRE_SPARK=1 python -m pytest -q -ra` | **Exited 1 as intended**: PySpark unavailable, no mandatory runtime pass claimed |

## Integrity and artifacts

Every file path in both original ZIPs is retained. The source of all original Terraform `.tf` files, Glue/Lambda runtime source, common PySpark and SQL modules, sample CSV, original pipeline and metadata is unchanged. The original 27 canonical skills and 27 Claude adapters, eight Codex and eight Claude role definitions are present. Some instructions, compatibility entrypoints, CI, docs and one test fixture were updated; no test assertion was removed. The old v0.3 guide from the ZIP is preserved in `history/end-to-end-delivery-guide-v0.3.md`; active guide starts from the separately supplied dual-assistant revision. The original v0.2 guide and validation reports remain. See `history/profile-evolution-inventory.json` for exact SHA-256 comparisons and path classifications (the inventory omits its own hash).

Build output SHA-256, all matched byte-for-byte to v0.3:

| File | SHA-256 |
|---|---|
| `dist/customers_job.py` | `11a8daa753b3adb9eb62ee2cf9517bf7a8b3a627ce99841c1a207e9baddd6a1c` |
| `dist/datalake.zip` | `bc4cc08f21df4b45d8f0ec7b56de3a49cf8a538f85254b79c348ab5a235dbda4` |
| `dist/file_validator.zip` | `7fdb02adc2841900cd533558b3acbed8ec3ae6b8c896201d633535eb53fa1cb6` |
| `dist/manifest.json` | `c1be7a4264dde404d6d3fcc370250b1e2f4eea76e84b07d50b10279cb9e9f1e9` |

## Not executed and known limitations

- Environment: Linux, Python 3.13.5, OpenJDK 21, no Python 3.11 executable, no PySpark, no Java 17 and no Terraform. The original pinned AWS Glue 5.0 baseline remains Python 3.11, PySpark 3.5.4 and Java 17. Structural tests on Python 3.13 do not certify supported runtime compatibility.
- Six Spark tests omitted: original end-to-end snapshot/replay and five advanced Spark tests. No `run-local`, `run_uc001`, Spark SQL/Parquet execution, Jupyter kernel execution, Terraform validation, actual CI workflow, Windows PowerShell, Codex or Claude Code skill discovery/subagent runtime, AWS or Azure deployment verified.
- Azure Native and Azure Databricks are design-only. Candidate vendor skill manifest does not install or activate anything. Exact upstream revisions and licenses must be reviewed before a future install.
- Existing provider-specific source paths intentionally preserved; selection is not a full physical repository split or automatic client export. Common methods and business code are not guaranteed compatible with every Spark runtime. Profile selection does not prove human approval; workpack validator remains unchanged and independent. CLI guardrails are not cloud authorization controls. No generic multi-pipeline generator, metadata compiler, autonomous agent engine, immutable promotion or post-plan production approval added.
- Future work: execute baseline supported runtime and IaC validations; independently review Azure Databricks implementation and official skills; approve resource ownership and cloud controls before enabling a second provider.
