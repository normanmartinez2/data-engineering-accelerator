# Validation report — v0.8.0 Microsoft Fabric Reference Implementation

Status: reference code and offline item definitions, not certified execution on Microsoft Fabric. Base: complete v0.7.0 ZIP. Claude Code remains the only supported assistant. No cloud requests, resource deployment, account access, or GitHub modifications performed.

## Observed local results

Linux, Python 3.13.5, pytest 9.0.2; Java available (not used for Spark). PySpark, Delta Spark and PyArrow absent; nbformat present. Python 3.11 / Java 17 is the local target baseline, not this observed environment. No claim of execution on Windows or managed Fabric. Runtime 2.0 is documented by Microsoft as GA/default, but migration compatibility is not verified. Local Spark 3.5.4 / Delta 3.2.1 baseline remains for regression.

| Suite | Passed | Skipped | Failed |
|---|---:|---:|---:|
| Factory | 203 | 6 | 0 |
| AWS Glue generated | 152 | 7 | 0 |
| Azure Native generated | 150 | 6 | 0 |
| Fabric generated | 161 | 7 | 0 |
| Databricks generated | 153 | 8 | 0 |

Suites overlap; do not aggregate counts. Factory tests include a subprocess executing the 11 offline Fabric-specific tests. The initial factory run (200 passed, 6 skipped, 2 failed) detected two old expectations (Fabric reference capability and Delta test dependency); corrected both and reran all suites. Final factory 203 passed, 6 skipped. The final docs/profile runtime label was clarified after the regression; the profile structure and offline tests were subsequently checked again. No implementation change after the final full-suite run.

## Observed checks

- Fabric profile selection, exact asset export, isolation from other three profiles, capability catalogue, and unchanged AWS/Databricks asset content.
- Build creates deterministic `application.zip` and `fabric-notebooks.zip` plus SHA-256 binary and content manifests. Existing LF/CRLF tests cover all four profiles.
- All four Fabric notebook files validated with nbformat; the three generated notebook sources compile. This is syntax/schema validation, not Spark execution.
- Fabric release renderer generated actual offline REST request files; tests decoded Base64, checked UUID binding, DAG dependency conditions, no retries, hashes, invalid targets and duplicate/missing IDs. No HTTP calls or vendor-side validation.
- Strict physical Delta test (`REQUIRE_DELTA=1 python -m pytest -q tests/unit/test_fabric_reference.py -k local_physical_delta`) failed as designed because Delta/Spark are missing (1 failed, 11 deselected). This diagnostic is separate from the default regression suite and is NOT a passing physical test.
- Three incremental batches plus replay executed against actual SQLite state in a Fabric-generated project. Observed watermark 3, 3 fact orders, EUR 42.50 and logical hash `ab033fe932af307e6ebebc5cc957958de2d4ee8f1c384f1548e20845e6b29bd6`, matching v0.7. The initial external SQLite path was rejected by the existing local-state guard; execution then succeeded in `data/local/`. This is common local engine regression, not OneLake or Fabric-native incremental execution.

## Pending certification

- Spark/Delta physical execution (both snapshot and reference QA), Java/Python target baseline, Fabric Runtime 2.0 migration.
- Real Fabric item API requests and notebook import/attachment, Lakehouse schema mode, table discovery, SQL analytics endpoint, workspace role/identity and connection mappings, actual Data Factory pipeline run and replay, independent QA from read-only compute.
- Cloud release with separate human approval, native Claude Code session, remote CI, AWS/Databricks/Fabric parity in actual runtimes. No Fabric-native SCD/MERGE, Copy activity, CDC, streaming, distributed multi-table transaction, production release, update-in-place, deployment-pipeline promotion automation or Terraform Fabric provider included. No claim that a workspace's actual environment is guaranteed by DEV/UAT labels; human ID verification and permissions are mandatory.

## Design decisions

Use non-schema Lakehouse, dedicated synthetic destinations and GUID-based OneLake paths. Pre-existing tenant/capacity/workspaces and compute, no credentials. Human submits the create-only REST definitions generated in stages, no automatic mutations. Source templates deliberately use zero GUIDs until rendered. Notebooks inline reviewed Python source; an identical copy of Databricks order logic is kept in the Fabric pack to avoid altering Databricks artifacts; a parity test detects drift. Candidate never imports the QA oracle. QA reads pinned actual Delta table versions, not agent-authored summaries. New CI steps configure local Delta but have not run remotely. The previous validation report and guide remain in factory history.
