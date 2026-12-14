# Validation report — v0.9.0 Azure Native Reference Implementation

## Scope and verdict

Built from the supplied v0.8 full ZIP. Azure Native now supplies concrete AzureRM infrastructure, Synapse Spark notebook stages, ADF linked service/pipeline PUT definitions, local Delta runner and independent physical data validator. Reference status describes supplied assets, not a verified Azure deployment. No credentials, cloud actions, production deploys, gate approvals or GitHub changes. Claude Code remains the sole supported assistant; native discovery/dispatch not executed here.

## Observed local results

Environment: Linux, Python 3.13.5, pytest 9.0.2, Java 21.0.12. This is diagnostic, not the declared Python 3.11 / Java 17 baseline. PySpark, PyArrow, Delta Spark, Terraform and Claude Code unavailable. Terraform download host failed DNS resolution. No provider schema validation, physical Spark/Parquet/Delta execution, remote CI or Azure authentication/network test.

| Workspace | Passed | Skipped | Failed |
|---|---:|---:|---:|
| Factory (final rerun) | 204 | 6 | 0 |
| AWS Glue | 152 | 7 | 0 |
| Azure Native | 164 | 7 | 0 |
| Microsoft Fabric | 161 | 7 | 0 |
| Azure Databricks | 153 | 8 | 0 |

Suites overlap; do not sum them as unique tests. Generated-workspace suites ran before final documentation-only changes. Factory final rerun included the updated selected profile export, build twice, LF/CRLF fingerprints, source parity, native-specific offline tests and all common regression. Three initial failures were outdated assertions about the old starter's coverage and lack of profile requirements file, corrected explicitly for the new capability declarations; no production deployment authorized by these changes. Selected Azure Native tests: 14 passed, 1 skipped (physical Delta). Python sources AST-parsed; three notebooks checked with nbformat; YAML parsed. Terraform tests are textual baseline assertions only, not HCL/provider validation. CI includes Terraform init without backend and validate; remote CI not executed. Build manifests carry actual SHA-256; no provider credentials used.

## Executable acceptance and limitations

- Offline REST renderer produces three Synapse notebook bodies, MSI AzureSynapseArtifacts linked service and ADF pipeline with three success-dependent activities. Validated by unit tests for consistent references, exact names/IDs shape, no PROD, matching environment, no overwriting output directories, deterministic generated notebooks and body hashes. Vendor API acceptance not observed. PUT may create or replace items; human owner must review live ownership/ETags before submission.
- Physical Delta snapshot lab uses actual shared stage code, writes two local runs and reads committed versions against the independent QA oracle. With `REQUIRE_DELTA=1` the physical test failed as intended because dependencies are missing; command `python -m scripts.run_synapse_local --destination <new-directory>` returned 2 and created no destination. No Delta result claimed. Expected snapshot: 9 orders, 3 accepted, 6 quarantined, EUR40.00. These remain expectations, not observed cloud outputs.
- Executed common SQLite incremental fixture in generated Azure Native project: batches 1–3 then replay 3; watermark 3, 3 fact orders, EUR42.50; persisted state independently read and digest checked. Final logical SHA-256 `ab033fe932af307e6ebebc5cc957958de2d4ee8f1c384f1548e20845e6b29bd6`, unchanged after replay. This is the v0.7 local engine, not native Azure incremental/Delta execution. `pipeline_plan --target delta --require-reference` returned 2, identifying missing `delta_merge`.
- All previous AWS, Databricks, Fabric and shared Azure packs, existing source transformations, and incremental engine preserved byte-for-byte. The new order transformation is identical to Databricks/Fabric. Prior guide and validation report preserved in factory history; inventory records all original paths and SHA-256 hashes. No workpack or credential copied.

## Required human certification

1. On Windows/Linux with Python 3.11 and Java 17, install pinned PySpark 3.5.4, Delta Spark 3.2.1, PyArrow, nbformat and required tools; execute strict Spark and Delta tests and real local lab. Capture actual logs and data.
2. Install Terraform 1.10.5, resolve AzureRM ~> 4.65.0 providers, run fmt/init/validate, review schema and exact plan in authorized subscription. Supply existing approved subnet, private DNS zones, backend, role identities and regional capacity. No plan/apply performed here. Private endpoint approval, storage bootstrap/Entra configuration, DNS, ADF-to-Synapse dispatch with private managed IR and RBAC propagation must be verified; staged provisioning may be required.
3. Human-approved DEV/UAT apply in separate environment, verify no public access and identity/least privilege; grant minimum required Synapse artifact/compute/credential RBAC to ADF identity. No PROD target or automatic cloud release.
4. Review exact release bindings and offline REST bodies, submit only under separate authorization, capture API response/operation IDs and actual resource definitions. Stage immutable synthetic source files, run pipeline twice with no overlap, observe execution logs and Spark IDs, and perform independent read-only Delta validation of actual versions and records. Delta commits are per table; no multi-table transaction. QA must control its evidence.
5. Run native Claude Code on a new authorized engineering task; measure discovery, subagents/hooks, context usage, human approvals and actual artifacts. No proof of runtime usage yet.

Not included: cloud-native incremental/CDC/streaming/MERGE, Purview/catalog registration, SQL pool, production landing zone, automatic triggers, promotion or rollback of live items. See selected `docs/agentic/azure-native-reference-guide.md`. Do not label v0.9 production-certified; no evidence of cloud parity yet.
