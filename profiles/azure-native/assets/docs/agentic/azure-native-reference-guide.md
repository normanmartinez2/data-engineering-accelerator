# Azure Native reference guide — v0.9.0

## Scope and architecture

Reference for a dedicated **synthetic DEV or UAT** Azure commercial-cloud environment. Not certified in Azure. The same Customer Order Analytics contract used by Databricks and Fabric is implemented with Synapse Spark 3.5 / Delta 3.2 and ADF orchestration. Sources are manually pre-staged CSV files; no production connectors, triggers, CDC or cloud-native incremental processing are supplied. Delta is path-based, not a registered Synapse catalog. No dedicated SQL pool or serverless SQL external tables are provisioned. The shared v0.7 local SQLite incremental/SCD engine remains separate.

```mermaid
flowchart TD
  T[AzureRM Terraform] --> S[ADLS Gen2]
  T --> A[Azure Data Factory and managed IR]
  T --> W[Synapse workspace and Spark pool]
  A -->|SynapseNotebook / managed identity| B[Bronze notebook]
  S -->|landing / CSV| B
  B --> C[Silver notebook]
  C --> D[Gold notebook]
  B --> E[Curated Delta paths]
  C --> E
  D --> E
  E --> Q[Independent QA / version-pinned reader]
```

The platform layer owns the resource group, storage, containers, network endpoints, workspace, Spark pool, ADF, managed integration runtime and scoped storage roles. The application layer owns three notebook artifacts, the linked service and a single ADF pipeline. Do not manage the same artifacts through Terraform and REST. G0-G6 and the human approval ledger remain mandatory; no deployment or gate approval is performed by the accelerator.

## Initialize and validate locally

From the factory, with Python 3.11:

```powershell
python -m scripts.init_project --name retail-native --cloud azure --platform native --delivery-mode standard --destination C:\dev\retail-native
cd C:\dev\retail-native
.\scripts\setup.ps1
.\.venv\Scripts\Activate.ps1
python -m scripts.profile validate
python -m scripts.profile run validate-metadata
python -m scripts.profile run build
python -m scripts.security_policy
python -m scripts.claude_preflight
```

Build writes `dist/application.zip`, `dist/synapse-notebooks.zip`, `manifest.json` and `content-manifest.json`. The ZIP contains unbound notebooks; it is not a deployable ARM template. Edit the Python sources and regenerate the `.ipynb` files; do not hand-edit embedded business logic. For regeneration within a selected project:

```powershell
python -c "from scripts.azure_native_release import ROOT,STAGES,notebook,as_json; [(ROOT/f'notebooks/platform/synapse_{s}.ipynb').write_bytes(as_json(notebook(ROOT,s))) for s in STAGES]"
```

Mandatory runtime tests (Python 3.11, local Java 17, PySpark 3.5.4, Delta Spark 3.2.1, compatible Maven JAR resolution):

```powershell
$env:SPARK_LOCAL_IP='127.0.0.1'
$env:REQUIRE_SPARK='1'
$env:REQUIRE_DELTA='1'
python -m pytest -ra
python -m scripts.run_synapse_local --destination C:\dev\native-delta-lab
```

The local runner uses the actual stage code on isolated local files, runs twice, reads the committed Delta versions and compares record-level results to the independent oracle. It refuses to certify without dependencies. It does not test Azure authentication, network, managed Synapse Spark or ADF dispatch. The separate common UC-001 example still exists.

## G2 — infrastructure and network readiness

Review `infrastructure/azure/`. Terraform 1.10.5 is the CI baseline; provider AzureRM ~> 4.65.0. This is a new root, not an upgrade to an existing platform. Required inputs: real subscription, Azure region with Synapse Spark 3.5 capacity, unique short project/suffix, DEV or UAT, approved private endpoint subnet, private DNS zone IDs (dfs, blob, dev), Entra admin group, landing operator and QA group object IDs. Review resource quotas, costs, residency, Azure Policy and resource name uniqueness. ADF/Synapse workspaces and storage use the same naming seed; separate roots/state and identities per environment. No `prod` target.

ADLS HNS, private containers `workspace`, `landing`, `curated`, TLS 1.2+, HTTPS, disabled shared keys/public access, LRS and Azure-managed encryption are the reference baseline. Choose replication, customer-managed keys, retention/backup, diagnostic settings and private networking according to approved NFRs. Storage containers use the ARM API to avoid a data-plane bootstrap dependency. The Synapse default filesystem is the workspace container. The Synapse workspace is managed-VNet and Entra-only; ADF uses a managed VNet IR. Operator private endpoints for DFS, Blob and Synapse dev use existing subnet and DNS zones. Synapse managed endpoints to storage and ADF managed endpoint to Synapse dev require owner approval. Azure-managed endpoint connection approval, DNS propagation, policy/quota and supported private IR dispatch for this activity **must be verified**, not assumed. If the private integration is blocked, stop; do not enable public access as a workaround. ADF Studio/portal private endpoint and DNS access, any additional Synapse web/SQL endpoints, firewall policy, egress controls and corporate landing-zone controls remain external prerequisites. No broad cloud IAM from Claude.

The Synapse runtime uses workspace managed identity for pipeline execution against the primary storage account (verify actual identity in the run). Interactive notebooks may use the interactive user; authorize separately. Storage RBAC assigns workspace and curated Contributor, landing Reader to workspace identity; landing operator Contributor on landing; QA Reader on landing and curated. ADF system identity dispatches to Synapse via an MSI-linked service. Synapse artifact/compute/credential RBAC is a different authorization plane: an authorized Synapse administrator must grant the ADF identity the minimum verified Synapse Artifact User/Compute Operator and workspace system credential permission required for this workload, then test access; no Azure ARM Contributor substitute. The QA group must separately have authorized Spark compute and artifact access without curated write permission. Workspace bootstrap/ACL, RBAC propagation and identity separation must be tested. No keys, SAS or tokens committed.

## G4/G6 — Terraform validation and controlled deployment

```powershell
terraform -chdir=infrastructure/azure fmt
terraform -chdir=infrastructure/azure fmt -check
terraform -chdir=infrastructure/azure init -backend=false -input=false
terraform -chdir=infrastructure/azure validate
```

These are static validation steps, not cloud proof. Provider download needs network. CI runs init/validate only. A human platform owner configures a separate remote Azure Storage backend with Entra/OIDC, private connectivity, locking and access controls before plan/apply. Backend creation, backend config and real `.tfvars` are external; do not store state locally or commit secrets. Use `example.tfvars.example` as input schema. Generate a saved plan against the exact authorized subscription, review it after planning and get explicit change approval before applying outside Claude. The sample does not grant itself permissions. Check endpoint approval and RBAC, confirm ADF-to-Synapse dispatch privately and test storage before proceeding. Terraform may require split/staged provisioning because of endpoint approval and managed identity propagation; no claim that a single apply has been tested. Record provider lock and sanitized output from `terraform output -json release_binding` once provisioned.

## Application release — actual environment binding

The release renderer never sends HTTP. It accepts actual Terraform output values, validates names and consistent DEV/UAT bindings, and writes five payloads and an index containing method, URL, token audience and SHA-256. Names are only shape guards, not environment attestations. Example with actual output assigned to `$b` (do not use invented GUIDs):

```powershell
$b = terraform -chdir=infrastructure/azure output -json release_binding | ConvertFrom-Json
python -m scripts.azure_native_release --account $b.account --target $b.target --workspace $b.workspace --factory $b.factory --pool $b.pool --subscription $b.subscription --resource-group $b.resource_group --destination C:\dev\native-release-dev
```

`bronze.json`, `silver.json`, `gold.json` are Synapse REST notebook bodies (API 2020-12-01), with real Spark pool and account bound, generated from source; `linked-service.json` is ADF AzureSynapseArtifacts with MSI and managed IR; `pipeline.json` is the ADF pipeline with concurrency 1, three success dependencies, no automatic retries or triggers (ARM API 2018-06-01). `request-index.json` records exact endpoints and upload order. PUT creates **or replaces** existing named resources. Before submitting, inspect live ownership and ETags, ensure new dedicated items or reviewed updates and back up existing definitions. Use conditional headers where supported, authorized token audiences, verify HTTP results and wait for long-running operation completion. Never submit the request index itself as an API body. Store sanitized release evidence outside the candidate's write authority. The code only renders requests; it does not fetch ETags, apply updates, run jobs or roll back live resources. No auto-deploy workflow.

Stage the approved fixtures with a human landing operator: `data/samples/customers.csv` and `data/samples/claude-certification/orders.csv` to `abfss://landing@<account>.dfs.core.windows.net/dea_reference/customers.csv` and `orders.csv`. Record exact hashes and ensure no source changes during both runs. Publish the three Synapse notebooks, then linked service, then ADF pipeline after verification. Validate linked service and pool binding; start a single authorized manual run in ADF. No trigger. Direct manual notebook runs must not overlap pipeline runs. Observe activity run IDs, Spark application IDs, status/logs and Delta versions. On failure, stop and inspect partial state before retrying. Delta transaction atomicity is per table; no atomic multi-table publish or generation pointer. Do not use this reference against existing curated business tables.

## G5 — data-level independent acceptance

Physical output paths in `abfss://curated@<account>.dfs.core.windows.net/dea_reference/` are `bronze_customers`, `bronze_orders`, `silver_orders`, `quarantine_orders`, `gold_revenue`. Gold expected: Spain (ES) 2 orders and EUR20.00, Uruguay (UY) 1 order and EUR20.00. Input orders 9, accepted 3, rejected 6. These are specifications, not observed cloud outputs. Schema and record-level validation use the shared QA oracle, not the implementation. Use a reviewed QA Spark session with repository sources installed/available, read-only data access and no candidate write permission. For instance, import `scripts.validate_synapse_reference.validate_tables` and invoke `validate_tables(spark, actual_account, 'dev')` in that session; save the returned evidence in QA-controlled storage. CLI available when an authorized Spark runtime can access the storage. The reader pins each table to a Delta version. Run only after all stages complete, with no overlapping writers; version pinning does not guarantee multi-table consistency if writes overlap. Compare results and record input hashes/commit/run IDs/versions on two independently observed runs. This QA report alone does not grant G5/G6 or certify identity/network. Check ADF success/failure, logs, network and negative authorization separately.

## G0-G6 and Claude Code

G0 source access and scope; G1 contracts and rules; G2 architecture, capabilities, identity, network, Spark 3.5 and cost; G3 dependencies and stories; G4 code, Terraform, notebooks and release definitions; G5 independent readback/replay and observed runtime evidence; G6 approved exact release and operations/rollback plan. Use `/create-azure-platform`, `/create-synapse-spark-job`, `/create-adf-pipeline` only with authorized scope. Do not self-approve, mutate cloud from agents, or write private inputs to Git. `reference` is code availability, never a runtime certification. Keep business logic portable; this profile deliberately copies the existing Databricks/Fabric order logic byte-for-byte, checked by regression, to preserve prior artifacts.

## Official technical references

- Synapse Spark 3.5 runtime: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-35-runtime
- ADF Synapse notebook activity: https://learn.microsoft.com/en-us/azure/data-factory/transform-data-synapse-notebook
- Synapse Notebook API: https://learn.microsoft.com/en-us/rest/api/synapse/data-plane/notebook/create-or-update-notebook?view=rest-synapse-data-plane-2020-12-01
- ADF Linked Service schema: https://learn.microsoft.com/en-us/azure/templates/microsoft.datafactory/factories/linkedservices
- ADF managed networking: https://learn.microsoft.com/en-us/azure/data-factory/managed-virtual-network-private-endpoint
- Synapse storage identity: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-secure-credentials-with-tokenlibrary
- Synapse roles: https://learn.microsoft.com/en-us/azure/synapse-analytics/security/synapse-workspace-understand-what-role-you-need
- Terraform provider: https://registry.terraform.io/providers/hashicorp/azurerm/4.65.0/docs/resources/synapse_workspace
