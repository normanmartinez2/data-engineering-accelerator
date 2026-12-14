# Validation report — v0.6.0 Azure Databricks Reference Implementation

## Scope and actual execution environment
The v0.5.3 full archive is the baseline. This release adds a second reference implementation: Azure Databricks batch snapshots over managed Delta, two Terraform roots, Lakeflow Jobs, a Declarative Automation Bundle, wheel packaging, local Delta replay and read-only Unity Catalog QA. No cloud calls, resources, credentials, official skill imports from upstream, or native Claude Code sessions were executed. AWS reference assets and original shared transformation code and Terraform are preserved byte-for-byte; Azure Native and Fabric remain starters.

The available Linux environment was Python 3.13.5 / OpenJDK 21, without PySpark, PyArrow, delta-spark, Terraform, Databricks CLI or Claude Code. The supported local engineering baseline remains Python 3.11 / Java 17 / PySpark 3.5.4 / delta-spark 3.2.1 for the selected Databricks profile. The package source returned no PySpark distribution and GitHub DNS resolution failed when checking the official skills upstream. No vendor schema or runtime validation was performed.

## Observed local tests
| Workspace | Passed | Skipped | Failed |
|---|---:|---:|---:|
| Factory | 174 | 6 | 0 |
| AWS Glue generated project | 124 | 7 | 0 |
| Azure Native generated project | 122 | 6 | 0 |
| Microsoft Fabric generated project | 122 | 6 | 0 |
| Azure Databricks generated project | 125 | 7 | 0 |

Each suite was executed in its own generated directory using `python -m pytest -q -ra`. Shared tests overlap; totals are not unique. The Databricks suite contains the new physical local Delta round-trip/replay test, skipped because Spark/Delta are absent. Other omissions are Spark-dependent and physical Parquet tests. Strict `REQUIRE_SPARK=1` exited 1, reporting PySpark unavailable. The new local Delta runner exited 2 with missing dependencies and created no evidence directory. No skipped test counts as a pass. Factory profile validation, central policy drift check and synthetic hook subprocess preflight passed.

The generated Databricks wheel was built, checked for complete RECORD hashes, rebuilt deterministically, and installed from the local wheel using pip `--no-index --no-deps --ignore-requires-python --target <temporary-path>` solely to inspect metadata and import its entry point on Python 3.13. `dea-databricks-reference` version 0.6.0 and `run = platform_runtime.databricks_job:main` were observed; no Spark runtime was imported/executed. The override was diagnostic, not support for Python 3.13. Existing source ZIP content, LF/CRLF reproducibility checks, AWS historical package content, selected-only export, capability registry, native skill and guardrail regression tests passed. Python AST, YAML, JSON and TOML parsed; Terraform HCL and Bundle schemas were not vendor-validated.

The skill importer was exercised against a local synthetic Git repository with an upstream-shaped origin string: review exact commit blobs, selected copy, LICENSE/NOTICE, hash verification, no-overwrite and drift rejection. This does not establish upstream authenticity, compatibility or native Claude discovery. Actual official assets are not included or installed; human import requires separately verified source and approval.

## Remaining certification and operational limits
- Run strict Spark/Delta, physical Parquet and notebook validation in the supported environment. No claim that managed Delta tables or local Delta output have been observed yet.
- Both Terraform roots require `init -backend=false` and `validate`, approved provider locks, network/backend/state decisions and real plans. No CLI available here. Existing regional metastore assignment, dedicated UC-compatible compute, network integration/private endpoints and workspace principals are prerequisites. Lab-only explicit public network decision if approved. No enterprise landing zone, workspace binding, automatic compute provisioning, diagnostic configuration or production target.
- Vendor Bundle `validate` with authorized CLI/profile, verify sync exclusion/artifact upload and identity/compute compatibility; then independently approve a non-production deploy/run and capture logs and run IDs. No deployment workflow enabled for Databricks.
- Independent QA validates actual Delta versions and full records from a read-only session; local replay code is supplied but unexecuted. Cloud replay requires two real job runs and independent review. Multi-table snapshot writes are not group-atomic. No CDC, streaming, incremental MERGE, SCD2, Lakeflow Declarative Pipelines or production recovery implemented.
- AWS v0.5.3 Claude certification exercise remains open; Databricks workload is a supplied reference implementation, not evidence that Claude generated the pipeline in a native session. No observed AWS/Databricks functional parity yet. No self-approved gates, runtime certification, production readiness or real measurements of assistant performance.
- The CI workflow has offline/provider-download Terraform validation steps and strict selected-profile tests configured; remote CI has not executed. The guardrail is heuristic, not a sandbox. Verify native hooks, skill discovery and permissions in Claude Code on the target machine. Human review of official skills, license, dependencies and any external instructions remains mandatory.
