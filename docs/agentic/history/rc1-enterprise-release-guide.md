# Enterprise release verification — v1.0.0-rc1

**Status: release candidate.** Four reference profiles; no managed cloud execution or native Claude certification is asserted. The release decision belongs to independent humans. Do not equate a `reference` capability or a successful structural test with a certified runtime.

## Verification tiers

| Tier | Scope | Passing evidence |
|---|---|---|
| Local | Generated repository, policy, metadata, deterministic builds, pytest (diagnostic skips disclosed), actual SQLite microbatches and replay | Process logs, actual build ZIP/wheel hashes, physical SQLite, row-level fixed acceptance, four-profile logical parity |
| Runtime | Python 3.11 + Java 17 + Spark 3.5.4 + PyArrow + Delta 3.2.1 for Azure; strict test suite without skips; actual Parquet/Delta snapshots and replay; executed notebook; Terraform init/validate where applicable | Raw logs, schemas/actual data, physical output inventory, test results, runtime versions. No credentials or cloud resource changes |
| Cloud | Separately approved DEV/UAT environments; real vendor runtime, identity, network, release, actual job/pipeline execution and QA | Reviewed commit + exact release artifact, deployment and run IDs, source hashes, actual output data and version references, independent QA read, replay, reviewed permissions and operational evidence |
| Enterprise release | All four cloud profiles + native Claude Code on new engineering task | Named independent owner, required G0–G6 human decisions, reviewed license/IP and operational acceptance; approval outside the tool |

## Run the matrix locally

From the neutral factory, in an isolated account **without cloud credentials**. The output must be a new directory outside the factory. The tool creates four fresh, enterprise-mode projects there and runs fixed local commands; do not run against live data or client repositories. `local` tier may report skipped runtime tests. `runtime` fails closed if any required dependency, test or check fails.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e '.[test,notebook]' 'boto3>=1.35,<2'
python -m scripts.release_check matrix --tier local --destination C:\dev\dea-local-evidence
python -m scripts.release_check audit --destination C:\dev\dea-local-evidence
```

For strict runtime, install Java 17, Terraform 1.10.5, and (in the isolated Python 3.11 environment):

```powershell
python -m pip install -e '.[test,spark,notebook,parquet]' 'delta-spark==3.2.1' 'boto3>=1.35,<2'
$env:SPARK_LOCAL_IP = '127.0.0.1'
python -m scripts.release_check matrix --tier runtime --destination C:\dev\dea-runtime-evidence
```

Terraform init requires provider download access; Delta Spark may need Maven artifacts. These commands do not call Terraform apply, plan, or cloud APIs. The Spark and Delta labs may take significant time. `runtime` validates Python/Java before any certification attempt. `audit` re-reads the physical SQLite, checks actual build/log/data file hashes, and compares all four reports; it does not rerun Spark or authenticate an attestation. Keep proof directories in a controlled QA store; SHA-256 integrity alone does not establish who generated the data. A failure remains failure, not an accepted skip. For a selected project use `selected` instead of `matrix` in a fresh, synthetic generated repository. The command does not approve any project gate.

## Reference parity

The shared Python transformation is `src/platform_runtime/order_transformations.py`. The three Azure adapters retain their existing notebook/Job rendering and cloud I/O. AWS receives `scripts/run_aws_reference.py`, which executes the same business rules using local Spark and physical Parquet, independently re-read by PyArrow. Existing AWS Customers Glue Job, Terraform and deployed ZIP contract remain unchanged; the new local Orders workload is not an automatically deployed Glue Job. The three Azure snapshot labs use physical Delta; local runs do not exercise Fabric item APIs, Lakeflow, Unity Catalog or ADF dispatch. The fixed oracle is independent of implementation. Expected snapshot: 9 orders, 3 accepted, 6 quarantined, EUR40.00. The separate incremental fixture: 3 batches, 3 final orders, EUR42.50; full SCD history and replay; SQLite only. Delta MERGE is Databricks-only, unverified until the strict Delta test executes. No native cloud incremental parity is claimed.

## External certification checklist (human-owned)

- Create clean Git baselines and immutable reviewed artifacts; record commit, artifact/input hashes, environment and runtime versions. Resolve IP/license before distribution; no license assigned without owner authorization.
- AWS: Terraform provider validation, authorized exact plan, isolated DEV environment, deploy existing Customers Glue reference, execute and independently read actual S3/Parquet. For common Customer Order parity, implement/review the new Orders Glue integration and capture actual output; local lab alone does not cover Glue execution. Validate Glue catalog, IAM, logging and no destructive permissions.
- Databricks: Terraform AzureRM/Databricks validation and approved plan; existing metastore and compute; `databricks bundle validate` with real approved identity/config; approved DEV deployment, run Jobs twice, capture actual UC table versions and independent read. Import official skills only after review; check native discovery. Separate runtime and QA identities.
- Fabric: verify supported workspace runtime and capacity, authorized creation of Lakehouse, notebooks and pipeline; validate OneLake permissions and actual pipeline run IDs, independently read actual Delta versions and SQL endpoint as applicable. Local Spark 3.5 baseline is not proof of managed Fabric Runtime 2.0 compatibility.
- Azure Native: Terraform provider validation and approved plan; private endpoint/DNS and managed IR connectivity, separate Synapse RBAC, ADF MSI, actual notebook pipeline dispatch and independent ADLS Delta reads. Record actual runs and table versions.
- Claude Code: run the existing AWS certification exercise with a new implementation, observe native skills, subagents and actual hook dispatch; confirm read-only/denied/allowed operations safely without real destructive commands; record interventions, logs and approvals. Do not use the prebuilt parity reference to satisfy the independent new-task exercise.
- For every environment: exact deployment authorization; record identities and access checks, no secrets in proof. Run two controlled executions with frozen input, capture independent QA results. Check failure/retry/replay, partial writes, monitoring, recovery, cost boundaries, data quality and traceability. No production go-live authorized by this release.

No release status is inferred from manually typed summary JSON. Review source, logs, actual files and independent QA under separate permissions. Cloud evidence is not included in this RC. The `enterprise_release_authorized` field always remains false; the reviewer must record an explicit external decision. See `VALIDATION.md` for observed results.
