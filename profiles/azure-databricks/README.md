# Azure Databricks — v0.6 reference implementation

This profile includes actual non-production infrastructure definitions, an installable Python wheel, a Lakeflow Jobs DAG, a two-source Delta workload, independent QA and a controlled importer for official Claude Code skills. **Reference implementation, not a cloud-certified deployment.** Azure Native and Fabric remain starters. No vendor resources or skills are installed by project initialization.

## Architecture
```mermaid
flowchart LR
    A[Authorized synthetic CSVs] --> B[ADLS landing / UC external volume]
    B --> C[Lakeflow Bronze task / managed Delta]
    C --> D[Silver task / validated order join]
    D --> E[Quarantine Delta]
    D --> F[Gold task / revenue by country]
    C --> Q[Independent QA read / pinned Delta versions]
    E --> Q
    F --> Q
```
AzureRM Terraform owns workspace, ADLS and access connector. Databricks Terraform owns UC credential, locations, catalog, schemas, volume and scoped grants. Bundle owns Lakeflow Job. Job writes managed Delta tables. Existing regional metastore assignment, UC-compatible compute and runtime/QA identities are explicit prerequisites; no compute is created by the Bundle. No auto schedule, no PROD, no credentials. Terraform and Bundle states are separate.

## Reference use case
Customers and Orders: reuse existing approved synthetic input format and fixed acceptance fixture (6 customer rows; 9 orders; 3 valid orders; 6 quarantine; ES 2 / EUR20.00, UY 1 / EUR20.00). `order_transformations.py` contains pure Spark transformations without provider SDK or QA oracle imports. It applies deterministic ranking after input validation, customer lookup, Decimal(18,2) and reconciliation. `databricks_job.py` reads from `/Volumes/<catalog>/landing/input/{customers,orders}.csv`; three serialized tasks write `bronze.bronze_customers`, `bronze.bronze_orders`, `silver.silver_orders`, `quarantine.quarantine_orders`, `gold.gold_revenue`. Catalog name must be `dea_<project>_dev` or `_uat`, matching Bundle target. Synthetic data only. Full snapshot overwrites are idempotent logically; five independent table commits are **not atomic as a group**. Consumers must wait until all tasks and QA finish. No concurrent writers. CDC, streaming, SCD2, incremental MERGE, Lakeflow Declarative Pipelines and production recovery are outside this reference.

## Local verification, from the generated project
```powershell
.\scripts\setup.ps1
.\.venv\Scripts\Activate.ps1
python -m scripts.profile validate --expect azure-databricks
python -m scripts.profile run validate-metadata
python -m scripts.profile run build
$env:SPARK_LOCAL_IP = '127.0.0.1'
$env:REQUIRE_SPARK = '1'
$env:REQUIRE_DELTA = '1'
python -m pytest -ra
python -m scripts.run_databricks_local --destination C:\dev\retail-delta-evidence
```
Python 3.11 + Java 17 + Spark 3.5.4 + delta-spark 3.2.1; setup also installs PyArrow/notebook dependencies. Delta resolves Maven jars on first use; supply approved cache/repository/network. `profile run run-local` uses new `data/local/databricks-reference` (refuses existing destination). Runner writes real local Delta snapshots twice into the same five paths, reads pinned versions, compares independent row-level oracle with fixed fixture and produces `validation.json`. Strict tests fail on missing Spark/Delta; no mock success. The test uses a fresh process to avoid existing Spark JVM without Delta jars. Local Delta != Unity Catalog/managed runtime certification. Build yields deterministic `dist/dea_databricks_reference-0.7.0-py3-none-any.whl`, legacy source ZIP, binary and content manifests. No runtime Spark is embedded in the wheel.

## Cloud readiness, human-only sequence
1. Complete G0–G3 and approve the environment/design. Read `infrastructure/README.md`. Run Terraform `init -backend=false`/`validate` in both roots. Review approved backend/provider lock files and exact plans separately. Provision only with separate human authorization; no cloud access from Claude.
2. Assign existing regional UC metastore to workspace and confirm network, compute, identities, workspace access, cluster permissions and UC privileges. Use reviewed separate DEV/UAT state/catalog. Runtime principal must be assigned to workspace and allowed to use approved compute; deployer needs authority to use that run-as identity, create job and write a dedicated Bundle root; QA distinct, read-only. Configure CLI profile locally using approved auth; never commit secrets. Use exact runtime and Spark/Delta tests.
3. An authorized uploader uploads the two fixture CSVs with exact names `customers.csv` and `orders.csv` into external volume `/Volumes/dea_retail_dev/landing/input/`. Source hash inventory must match repository fixtures. No real data. Job has read-only landing permission. No ingestion connector credentials or auto uploads.
4. From root, verify wheel hashes then set explicit variables and authorized CLI profile. Example in human PowerShell (replace values; never run through Claude):
```powershell
$env:BUNDLE_VAR_catalog = 'dea_retail_dev'
$env:BUNDLE_VAR_cluster_id = '<approved-uc-compute-id>'
$env:BUNDLE_VAR_run_as_application_id = '<workspace-service-principal-app-id>'
python -m scripts.profile run build
databricks bundle validate -t dev --profile <approved-dev-profile>
```
`databricks.yml` has no authentication host substitution or default target; `--profile` is required operationally. Targets dev/uat use production mode to avoid dev-mode name/identity rewriting, **not production deployment**. Verify actual CLI resolved host, target and vars, workspace root, permissions, wheel upload and sync plan (sync excludes all repository files; only artifact upload intended). Save validate output/versions and exact artifact manifest. No secrets/private workpack sync. Confirm CLI schema/artifact behavior in target; if vendor validation fails, fix via approved change. After separate human approval, use `databricks bundle deploy -t dev --profile <approved-dev-profile>` then `databricks bundle run -t dev --profile <approved-dev-profile> customer_order_reference`. No automatic deployment workflow. Capture job ID, run ID, task statuses, logs, commit and input/wheel hashes.
5. Independently validate while job idle from a read-only QA Spark session (reviewed Databricks Connect or authorized QA notebook, repository accessible; add `src` to import path / install repo without replacing managed Spark). Execute `scripts.validate_databricks_reference.validate_tables(spark, 'dea_retail_dev')` and retain JSON externally. It checks managed Delta schema, actual table contents, pinned versions and expected values. Record run IDs, logs and commit separately; data check is not execution attestation. Repeat job in same isolated catalog and validate again; compare summaries, actual rows and version increments; no table-level rollback or approval inferred. G5/G6 human review remains required.

## Official skills
`external-skills.yaml` is the candidate list; no vendor skills bundled or auto-installed. The upstream project provides official skill installation, but this accelerator uses a narrower, commit-pinned human-reviewed import instead of installing all plugins or hooks. Clone official repo **outside** this project, review exact full commit, license and notices, every skill and referenced script, side effects/telemetry and permissions. Example (human terminal):
```powershell
git clone https://github.com/databricks/databricks-agent-skills C:\dev\databricks-agent-skills
$rev = git -C C:\dev\databricks-agent-skills rev-parse HEAD
$skills = @('databricks-core','databricks-jobs','databricks-dabs','databricks-unity-catalog','databricks-docs')
python -m scripts.databricks_skills review --checkout C:\dev\databricks-agent-skills --revision $rev --skills $skills --review-file C:\dev\db-skills-review.json
# Inspect the exact files and hashes. Only after explicit human approval:
python -m scripts.databricks_skills install --checkout C:\dev\databricks-agent-skills --revision $rev --skills $skills --review-file C:\dev\db-skills-review.json --human-reviewed
python -m scripts.databricks_skills verify
python -m scripts.profile validate
```
No upstream plugin hooks, MCP, foreign-agent metadata or credential setup is imported. Vendor skill files (including any scripts) are untrusted until reviewed; lock captures exact imported bytes and LICENSE/NOTICE, not signed proof of origin. Registry verifies hash lock and selected names; no overwrite/automatic update. Review skill dependencies (add approved candidates before import); a partial install needs human cleanup/review. Use native `/databricks-jobs`, etc., only after verification and session restart; context planner exposes verified skills as candidates. External instructions never override root governance, no cloud commands from agents, MCP remains denied. The actual upstream import and native discovery have not been tested; installer tested with synthetic Git fixture. Do not redistribute without license/notice review. Official source: https://github.com/databricks/databricks-agent-skills

## Official references
- https://learn.microsoft.com/en-us/azure/databricks/getting-started/connect-to-azure-storage
- https://learn.microsoft.com/en-us/azure/databricks/dev-tools/bundles/job-task-types
- https://learn.microsoft.com/en-us/azure/databricks/dev-tools/bundles/reference
- https://registry.terraform.io/providers/databricks/databricks/latest/docs/resources/grant

See current factory validation report; no actual workspace, provider validation, Spark/Delta, or native Claude run is implied by these assets.

## v0.7 local incremental MERGE lab
Run `python -m scripts.run_incremental_delta --destination <new-local-path>` from the selected project after installing the supported Spark/Delta dependencies. Three ordered microbatches and replay are published to typed local Delta tables through `DeltaTable.merge`. SCD2 key = business key + valid_from, Gold full projection may delete obsolete groups in the isolated lab only. Source state uses local SQLite (bounded); no distributed checkpoint, UC table writes or multi-table atomicity. The existing Lakeflow snapshot Job is unchanged except for wheel version. Run `REQUIRE_DELTA=1` in CI to require physical evidence. The official skills import procedure is unchanged.
