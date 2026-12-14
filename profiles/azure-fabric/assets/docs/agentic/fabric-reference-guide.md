# Microsoft Fabric reference — v0.8.0

## Scope and prerequisites

Reference: Customer Order Analytics (synthetic only), batch snapshot, non-schema Lakehouse, dedicated DEV or UAT capacity-backed workspace. The administrator owns tenant configuration, capacity, workspace, networking, data access, identity, runtime and licensing. The local lab retains Spark 3.5 / Delta 3.2 for compatibility with the earlier accelerator. Microsoft documents Fabric Runtime 2.0 (Spark 4.1 / Delta 4.2) as GA and default, while Runtime 1.3 is in announced end-of-support (EOSA). Prefer a supported runtime and explicitly validate this workload under Runtime 2.0 before cloud use; the 1.3 mapping is a compatibility baseline, not a recommendation for new production projects. The notebook requires a classic Spark session, not Spark Connect. See https://learn.microsoft.com/en-us/fabric/data-engineering/runtime-2-0-migration-guide. No provisioning, scheduling, updates, deletes, credentials or automatic release. Do not use any existing business Lakehouse. The runtime guards check identifiers and mode, not the actual workspace authorization. Names are conventions, not authorization. The human reviewer must verify the IDs and empty dedicated destination, enforce single execution, and approve security and release. A separate QA identity should have read-only access. No PROD target.

## Architecture

OneLake `/Files/dea_reference/customers.csv` and `orders.csv` → Bronze notebook → Silver notebook (valid and quarantine tables) → Gold notebook (revenue by country). Explicit GUID ABFSS URI `abfss://<workspace-guid>@onelake.dfs.fabric.microsoft.com/<lakehouse-guid>/Tables/<table>`; one flat table namespace, no schemas. The five Delta tables have per-table atomic commits only; no cross-table atomicity. Stop on failure, inspect all versions, rerun a full snapshot only after review. No automatic registration/SQL endpoint sync is claimed; verify tables in the Lakehouse explorer and SQL analytics endpoint after execution. No default Lakehouse attachment is required for path-based code, but the notebook runtime and identity must be configured by the operator. If platform restrictions prevent access, stop and resolve with admin. No Copy activity; sample files are manually staged. No Fabric-native incremental MERGE or scheduling in this release; v0.7 local SQLite remains available. Do not confuse it with Fabric runtime.

## Local workflow (PowerShell)

From factory: `python -m scripts.init_project --name retail-fabric --cloud azure --platform fabric --delivery-mode standard --destination C:\dev\retail-fabric`.

In generated project run `./scripts/setup.ps1`, activate `.venv`, `python -m scripts.profile validate`, `python -m scripts.profile run validate-metadata`, `python -m scripts.profile run build`. The generated notebooks in `notebooks/platform/fabric_bronze.ipynb`, `fabric_silver.ipynb`, `fabric_gold.ipynb` are standalone templates with intentionally invalid zero GUIDs. Do not run these unbound; use the release renderer. Candidate code lives in `src/platform_runtime/fabric_job.py` and `order_transformations.py`, with common customer transformations. The build inlines these source files to avoid relying on a deployed wheel or notebook import ordering. If source changes, regenerate the templates as a reviewed change using `scripts.fabric_release.notebook` and `as_json` (see command below). `fabric_customers.ipynb` is the prior starter example, not in the reference DAG.

```powershell
python -c "from pathlib import Path; from scripts.fabric_release import STAGES, notebook, as_json; r=Path.cwd(); [(r/f'notebooks/platform/fabric_{s}.ipynb').write_bytes(as_json(notebook(r,s))) for s in STAGES]"
$env:REQUIRE_SPARK='1'
$env:REQUIRE_DELTA='1'
$env:SPARK_LOCAL_IP='127.0.0.1'
python -m pytest -ra
python -m scripts.run_fabric_local --destination C:\dev\fabric-delta-lab
```

The local Delta lab writes and reads real Delta versions in a new directory, without contacting Fabric. Its runtime depends on Spark 3.5.4, Java 17 and Delta 3.2.1 / Maven jars. `REQUIRE_DELTA=1` fails if missing. The actual Fabric notebook code and orchestration require separate workspace testing.

## Offline release renderer and human submission

Complete G0–G6 as applicable; selection does not authorize deployment. Use the actual dedicated DEV workspace ID from Fabric UI, never example IDs. Resolve IDs from successful creation responses, not from display names. All outputs below must be new external directories. The renderer writes JSON bodies and a `request-index.json` with URL, method and body SHA-256; it makes no HTTP requests. Do not use generated definitions before human review. Review the decoded base64 contents and verify the SHA-256 before sending. `az rest` is a human-only example, not executed by the accelerator or Claude. Requires an authorized Entra login and appropriate Fabric item permissions/scopes; confirm tenant supports the identity. Review the exact requests, status codes, and returned workspace/item IDs. In case of HTTP 202, follow `Location` / `Retry-After`, poll operation until success, retrieve result if needed, and record ID. Do not blindly retry POST after a timeout; check existing items to avoid duplicate creation. Use fresh dedicated item names; no update semantics. Do not log tokens.

1. Set `$ws` to the approved workspace GUID (not supplied here). Render the Lakehouse:

```powershell
python -m scripts.fabric_release lakehouse --workspace-id $ws --target dev --destination C:\dev\fabric-release-1
```

Open `request-index.json` and `lakehouse.json`; submit the reviewed POST via Fabric REST client. For example, the human operator may use `az rest --method post --url "https://api.fabric.microsoft.com/v1/workspaces/$ws/lakehouses" --resource https://api.fabric.microsoft.com --body '@C:\dev\fabric-release-1\lakehouse.json'`. Confirm non-schema Lakehouse (`enableSchemas:false`); record its real ID in `$lh`. If the tenant cannot create non-schema Lakehouses, this reference needs a reviewed schema-aware adaptation; do not run as is. Upload `data/samples/customers.csv` and `data/samples/claude-certification/orders.csv` using the Lakehouse Files UI under `dea_reference`. Check exact bytes against local approved fixtures. Keep them immutable during runs.

2. Render three notebooks bound to the returned Lakehouse ID:

```powershell
python -m scripts.fabric_release notebooks --workspace-id $ws --lakehouse-id $lh --target dev --destination C:\dev\fabric-release-2
```

For each indexed request, submit its POST to `/notebooks`; ensure the created notebook contains the reviewed code and can attach to the approved Fabric runtime/identity. Record returned IDs as `$bronze`, `$silver`, `$gold`. Confirm all belong to `$ws`. Never run the notebooks against business data. Test one stage at a time initially if needed.

3. Render Data Factory pipeline:

```powershell
python -m scripts.fabric_release pipeline --workspace-id $ws --bronze-id $bronze --silver-id $silver --gold-id $gold --target dev --destination C:\dev\fabric-release-3
```

Submit reviewed POST to `/dataPipelines`. Verify in UI three `TridentNotebook` activities with `Succeeded` dependencies Bronze → Silver → Gold. No retries by default; ensure no overlapping jobs using operator scheduling/lock. Configure approved connection/identity if required by tenant. Run manually after human authorization and record actual job instance ID, activity statuses, timestamps, logs, definitions and source hashes. No success on failed/skipped activity. Do not treat API creation success as execution success.

4. Independent QA: from a separately authorized Fabric Spark session with reviewed QA checkout (not the candidate's editable checkout), set the Python import path to that checkout and invoke `from scripts.validate_fabric_reference import validate_tables; result = validate_tables(spark, workspace_id, lakehouse_id)`. This reads actual pinned Delta versions and recalculates expected records from trusted local synthetic CSVs. Save the returned report separately under QA control. Run while pipeline idle; compare first/replay reports and retain job logs. Expected 9 orders, 3 accepted, 6 quarantined, EUR 40.00. Verify `gold_revenue` in SQL endpoint if needed; sync may be asynchronous. This validator is read-only and does not attest job identity or approve gates.

5. Promotion: repeat renderer in approved UAT workspace with its own item GUIDs, and rerun acceptance. No data migration is implied. Git integration/deployment pipelines and Terraform provider automation are not implemented here. Cleanup/rollback is a separate approved operation; never delete existing data or workspace automatically. For snapshot failures, restore approved Delta versions or rerun under human control only after analyzing partial publication. Do not claim multi-table atomicity.

## Official sources (reviewed for API structure; no live vendor validation)

- https://learn.microsoft.com/en-us/rest/api/fabric/lakehouse/items/create-lakehouse
- https://learn.microsoft.com/en-us/rest/api/fabric/notebook/items/create-notebook
- https://learn.microsoft.com/en-us/rest/api/fabric/articles/item-management/definitions/datapipeline-definition
- https://learn.microsoft.com/en-us/fabric/onelake/onelake-access-api
- https://learn.microsoft.com/en-us/fabric/data-engineering/lakehouse-schemas
- https://learn.microsoft.com/en-us/fabric/data-engineering/how-to-use-notebook
- https://learn.microsoft.com/en-us/fabric/data-engineering/troubleshoot-lakehouse
