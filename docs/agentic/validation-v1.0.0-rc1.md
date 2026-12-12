# Validation report — v1.0.0-rc1 Enterprise Agentic Data Engineering Accelerator

## Scope and verdict

Built from the supplied v0.9 full ZIP. This is a **release candidate**, not final cloud-certified v1.0. The four isolated reference profiles remain; the duplicate Orders transformations were consolidated into one byte-identical shared source, and a separate local Spark/Parquet parity runner was added to AWS. The existing AWS Customers deployment artifacts and all original Terraform files are preserved. No cloud resources, GitHub changes, release approval, Claude Code execution or license assignment occurred.

## Observed results — local diagnostic tier

Environment: Linux, Python 3.13.5, pytest 9.0.2, Java 21.0.12. This is not the supported Python 3.11 / Java 17 runtime baseline. PySpark, PyArrow, Delta Spark, Terraform, Databricks CLI and Claude Code unavailable. A pip attempt to install PyArrow/PySpark/Delta Spark could not find a PyArrow distribution from the configured source. No remote CI executed.

| Workspace | Passed | Skipped | Failed |
|---|---:|---:|---:|
| Factory final regression | 218 | 6 | 0 |
| AWS Glue generated project | 166 | 8 | 0 |
| Azure Databricks generated project | 167 | 8 | 0 |
| Microsoft Fabric generated project | 175 | 7 | 0 |
| Azure Native generated project | 178 | 7 | 0 |

Suites overlap; do not sum them as unique tests. Skips are actual missing Spark/Parquet/Delta tests, including the new AWS physical parity test. Final matrix used `python -m scripts.release_check matrix --tier local --destination <new-directory>` on fresh enterprise-mode repositories. It checked the selected profile, policy, metadata, deterministic builds, pytest, all three ordered microbatches, inspected the actual SQLite state, executed replay, and compared the persisted state. The independent fixed acceptance fixture checked all fields of Customer SCD2, Product SCD1, order upsert and country aggregation. Each profile persisted 3 orders and EUR42.50 with watermark 3. Identical logical state SHA-256 `ab033fe932af307e6ebebc5cc957958de2d4ee8f1c384f1548e20845e6b29bd6`; physical SQLite SHA-256 `1b30466c0ba5c64d1e56874a689e5b89a4460913492352eb83f2bafa6a26f85b`. Common Orders source SHA-256 `34f99338b63c13234f9257a72b7ea1da5f3ac92f7924088de0204488257dc998`. No source code was changed after the final verification; documentation and CI dependency setup were updated afterward. The final matrix and repeat audit both returned 0, with `local_parity_passed: true`, `artifact_integrity_rechecked: true`, `cloud_certified: false` and `enterprise_release_authorized: false`. Audit re-read four saved SQLite files and checked saved build and log hashes; hashes are integrity, not authorship or signed attestation.

The repository includes the observed matrix result and runtime rejection result in factory history; the separate proof ZIP contains actual process logs, complete per-profile source and build hash reports, build artifacts and SQLite files. Those are synthetic local data only. The retained per-profile inventories describe exact source bytes at execution time; final release notes, guide correction (local boto3 dependency) and history files were finalized after those runs. AWS historical ZIP content regression was retained and passed. Actual stored proof can be audited without the generated project directories, from the factory using `python -m scripts.release_check audit --destination <extracted-proof-directory>`.

## Runtime rejection evidence

- Strict `matrix --tier runtime` returned 2: all four profiles rejected because Python 3.11 is mandatory. The environment also lacks Java 17, Spark, Delta, PyArrow and Terraform.
- `REQUIRE_SPARK=1 python -m pytest -q tests/unit/test_advanced_spark.py` returned 1: PySpark unavailable.
- `python -m scripts.run_aws_reference --destination <new-directory>` returned 2: PySpark/PyArrow unavailable; no output directory created. Physical Parquet and Delta snapshot parity are NOT observed. Expected Customer Order snapshot acceptance is 9 inputs, 3 accepted, 6 quarantined, EUR40.00. This is distinct from observed local incremental EUR42.50.
- New strict runtime workflow supplied but not executed in GitHub Actions. Its runtime tier requires no skipped tests, actual local Parquet/Delta labs, executed notebook, and Terraform init/validate (no backend or plan/apply) where applicable. Databricks Bundle CLI validation and actual provider/cloud API acceptance still require the appropriate authorized environment.

## Outstanding enterprise release requirements

1. Run strict runtime matrix on Python 3.11 / Java 17; resolve any Spark, PyArrow, Delta, notebook or Terraform provider issues. Validate managed Fabric runtime compatibility separately. No native distributed incremental parity established; Databricks MERGE is unexecuted here.
2. Implement and review the common Orders workload as an actual AWS Glue deployment if cloud snapshot parity across all four is required; the pre-existing AWS cloud reference covers Customers, not this new local parity lab. No existing AWS deployment behavior changed.
3. Provision approved DEV/UAT environments and record actual vendor run IDs, identity/network checks, exact source/artifact hashes, independent physical QA and replay per profile. No automatic production authorization.
4. Execute the separate new-task Customer Order certification with Claude Code, native skills/subagent/hook observation and human approvals; do not substitute the prebuilt parity workload. Official Databricks skills remain uninstalled until approved review.
5. Resolve licensing/IP, security review, distributed incrementals, monitoring/operational readiness and human release approval. See `docs/agentic/enterprise-release-guide.md`.

A successful local report is not managed cloud certification. Final v1.0 should remain blocked until the agreed release criteria are met and independently approved.
