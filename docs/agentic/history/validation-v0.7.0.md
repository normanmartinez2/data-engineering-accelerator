# Validation report — v0.7.0 Capability-Driven Engineering

## Scope
Baseline: complete v0.6 archive. The release adds three delivery modes, seven additional capability identifiers (25 total), strict metadata DAG compilation, a bounded local SQLite microbatch engine (SCD1, SCD2, fact upsert, as-of join and aggregation), and a Databricks-only typed local Delta MERGE laboratory. No new agents, skills, cloud profiles, deployment targets or automatic agent orchestration. The v0.6 Databricks snapshot Job retains its behavior with the updated 0.7.0 wheel. AWS profile implementation assets, original shared transformations and Terraform files are byte-identical to the baseline.

## Observed environment and tests
Linux, Python 3.13.5, OpenJDK 21; target Python 3.11 / Java 17 / Spark 3.5.4 / Delta 3.2.1 remains unchanged. PySpark, PyArrow, Delta Spark, Terraform, Databricks CLI and native Claude Code unavailable. `nbformat` installed, but no notebook kernel execution was performed. No network/cloud calls, infrastructure provisioning, credentials or official external skills installation performed. API usage reviewed against Delta documentation (https://docs.delta.io/delta-update/ and https://learn.microsoft.com/en-us/azure/databricks/delta/merge).

| Workspace | Passed | Skipped | Failed |
|---|---:|---:|---:|
| Factory | 202 | 6 | 0 |
| Generated AWS Glue | 152 | 7 | 0 |
| Generated Azure Native | 150 | 6 | 0 |
| Generated Microsoft Fabric | 150 | 6 | 0 |
| Generated Azure Databricks | 153 | 8 | 0 |

Executed `python -m pytest -q -ra` in each workspace. The suites overlap; do not sum them as unique tests. Skips are Spark, Parquet (PyArrow) and physical Delta runtime cases. One non-fatal pytest temporary-directory cleanup warning occurred in the Fabric run because suites ran concurrently. Exit status zero in all five normal suites. The final CLI integration test catches a syntax issue found during development, corrected before final suites. All Python source AST and JSON/YAML/TOML syntax parsed. Profile structural validation, settings policy drift, LF/CRLF and AWS historical artifact content regression tests passed. Databricks wheel built and validated by the existing RECORD and reproducibility tests; no installation of the new wheel or vendor Bundle schema validation was performed in this release.

Strict negative checks: `REQUIRE_SPARK=1 python -m pytest -q tests/unit/test_advanced_spark.py` exited 1; `REQUIRE_DELTA=1 python -m pytest -q tests/unit/test_incremental_delta.py` in selected Databricks exited 1; `scripts.run_incremental_delta` exited 2 before creating a destination due to missing runtime. These are dependency blockers, not passing runtime tests. `scripts.pipeline_plan --target delta --require-reference` returned zero for the Databricks reference assets and 2 for AWS due to missing Delta coverage. Factory CI now exports REQUIRE_DELTA=1 when Databricks profile requirements are installed; remote CI not executed here.

## Actual executed local retail microbatches
Four separate generated customer projects were used (AWS Glue, Azure Native, Fabric, Azure Databricks). In **each** project, executed the three synthetic input JSON batches using the real SQLite local runner, replayed batch 3 in a separate process, then read the physical persisted database using `scripts.inspect_incremental --include-rows`. This is a genuine local execution of common portable engineering logic, not Spark or cloud execution. All four outputs have the same canonical state SHA-256:

`ab033fe932af307e6ebebc5cc957958de2d4ee8f1c384f1548e20845e6b29bd6`

Watermark = 3; replay = true, same state hash and row counts. Physical rows read from SQLite in every project:

| Projection | Rows | Observed result |
|---|---:|---|
| dim_customer | 3 | C1 ES version expired at 2026-02-01; C1 FR current, C2 UY current; unchanged C1 event in batch 3 advanced last_event only |
| dim_product | 1 | P1 category Education (Type 1 overwrites Books) |
| fact_orders | 3 | O1 = 1250 cents, O2 = 2000, O3 corrected to 1000 |
| gold_country | 3 | ES = 1250 cents/1 order, FR = 1000/1, UY = 2000/1; total 4250 cents |

Actual inspection output (all four projects) is preserved in factory audit-only `history/retail-incremental-v0.7-observed.json`. It is synthetic observed data, not a customer's evidence. No physical SQLite database or generated client directory is included in the release ZIP.

Regression cases cover stable topological order, cycles/missing dependencies/unknown operations, schema/types, duplicate/conflicting events, SCD2 half-open validity, SCD1 overwrite, corrections, join integrity, amount validation, no-op/replay, old sequence replay returning latest state, sequence gaps, rollback and restart, mismatched manifest, tampered state, missing inputs, delivery mode selection and enterprise narrative checks, and actual planner CLI. Existing governance tests remain. Lightweight combines review meetings, not seven individual gate approvals or mandatory artifacts. Enterprise adds structural narrative checks; no content approval or named reviewer authenticity certified.

## Limitations and remaining certification
- SQLite is a bounded single-machine local reference (10,000 rows/source/batch, 8 MiB/batch and 100,000 rows/projection), not a distributed processing service. It uses a contiguous sequence watermark, not source-native timestamp/CDC ingestion. Gold recomputes from local facts; corrections use a single event time for fact occurrence and update. Late events, deletes and backfill are not implemented; invalid batches fail atomically, no row-level quarantine for this lab. Logical state hashes are integrity checks, not signatures.
- Delta MERGE code is delivered, **not physically executed**. The lab compares typed Delta output with the computed projection and independent fixed Gold expectations; not an independent proof of all business rules or a production validator. The MERGE adapter is local only, Delta commit per table; SQLite and Delta publication are not one transaction. Production requires distributed checkpoints, ordering, concurrency fencing, incremental compute, safe recovery, security and independent validation. No new Unity Catalog incremental tables or Lakeflow incremental DAG; existing snapshot Job remains. No automatic cloud resource or infrastructure generation from capabilities; planner derives requirements and a local execution order. Profile reference coverage is not cloud certification.
- AWS and Databricks retain reference maturity; Azure Native and Fabric remain starters. Shared local execution works in all four but does not demonstrate cloud equivalence. No real Spark/Parquet/Delta execution, Terraform validate, vendor bundle validate, cloud deployment, native Claude Code or official upstream skill discovery. Remote CI is configured but not observed. All must be completed separately before any cloud certification.
- Supported Windows/Python 3.11 target has not been executed for this release. No claim of production readiness or real customer project approval. No changes were made to any GitHub repository.
