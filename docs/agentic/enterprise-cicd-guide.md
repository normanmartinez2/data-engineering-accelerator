# Enterprise CI/CD — RC5

## RC9.1 — Trabajar conversando con Claude

El flujo principal es lenguaje natural. Abre la misma raíz de la instancia y explica tu objetivo; Claude consulta el estado, elige agentes/skills y ejecuta los scripts permitidos mediante el runner del proyecto. Los bloques CLI son referencias técnicas, salvo los pasos señalados como humanos (aprobación, activación, sincronización, registro, actualización, publicación y DEV autorizado). No los memorices ni los ejecutes rutinariamente. Consulta [Conversational Playbook](conversational-playbook.md). Si el guard bloquea una acción, no lo eludas.

**Ejemplo de prompt:** «Compara los proveedores CI/CD y estrategias de infraestructura/delivery considerando nuestro contexto; propone configuración para revisión humana».


> **RC9 instance mode:** client paths and project CLI examples below are relative to the internal project. Keep the outer Code workspace open; use `python -m scripts.instance run scripts.<module> ...` from Claude (tests: `python -m scripts.instance run pytest ...`). Human-only actions, setup and Git use an independent human terminal; no Git required to bootstrap. External generation and release verification examples are legacy/synthetic standalone routes, not the RC9 default. See [Self-Contained Instance Guide](self-contained-instance-guide.md).

## 1. Decide the delivery system during Discovery

The data platform and source control/CI provider are independent. Ask who owns the customer Git organization and deployment credentials, which runners can access private endpoints, whether the team already uses GitHub or Azure Repos, what approvals are required, whether DEV/UAT/PROD exist and what data can be committed. Do not create a repository or cloud credentials without authorization. The factory itself uses GitHub Actions for its regression; customer projects may use either provider.

From the English Project Setup Wizard select **Source control & CI/CD**. Choices: GitHub + GitHub Actions, Azure Repos + Azure Pipelines, Existing customer CI/CD, or Not decided yet (Discovery only). The Terraform/existing/pending infrastructure strategy and controlled/manual/existing delivery strategy are recorded, not architecture approval. Only `controlled` emits the optional synthetic Search CD workflow. Terraform reference files are retained even for existing infrastructure; do not apply them automatically. Bicep can be chosen by the customer's architect but RC5 does not generate Bicep. Environments are logical DEV/UAT/PROD; map them to customer names in the existing foundation and authorization records.

CLI alternative, from the factory:

```powershell
python -m scripts.init_project --discovery --name water-foundation --project-type greenfield --delivery-mode standard --cicd-provider pending --infrastructure-strategy pending --destination C:\dev\water-discovery
```

When the platform is known:

```powershell
python -m scripts.init_project --name water-foundation --cloud azure --platform native --delivery-mode standard --cicd-provider azure-devops --infrastructure-strategy terraform --delivery-strategy controlled --destination C:\dev\water-native
```

Use `github`, `azure-devops`, or `existing` instead of `azure-devops` as appropriate; `--platform` can be `native`, `databricks`, `fabric`, or `glue` with cloud `aws`. Non-interactive legacy calls without `--cicd-provider` retain GitHub for compatibility. The Wizard explicitly defaults Discovery to pending. A direct project cannot have pending CI provider. Neutral initialization has no active workflow. Before reviewing/activating a neutral implementation, the human updates `config/devops.yaml` to the agreed values (do not ask the agent to edit a protected file):

```yaml
schema_version: 1
provider: azure-devops
infrastructure: terraform
delivery: controlled
environments: [dev, uat, prod]
```

`python -m scripts.devops show` shows the configuration, `python -m scripts.devops validate` checks the workspace. The discovery review hash includes `config/devops.yaml`; if you change it after review, repeat `scripts.inception review-draft` and human review. Activation retains the selected provider. Existing RC4 discoveries lacking this file use legacy GitHub behavior; explicitly document a new decision and obtain a fresh review when moving to RC5. Existing implementation repos are not automatically migrated by the Wizard; use a reviewed Git change or a new scratch reference and compare generated files. Never overwrite an existing client repo.

## 2. Configure Git before development

Create a private empty repo in the customer's approved organization; not the public accelerator repo. Confirm IP/license and authorization for AI tooling. In the generated implementation root run `git init -b main` only if no Git repo exists. Inspect `git status --ignored`; stage reviewed code/config/specification paths individually, commit and set the approved remote URL (`git remote add origin <approved-url>` only if not configured). Human pushes. Do not force-add ignored source documents, workpacks, receipts, token files or Terraform state. GitHub uses `.github/pull_request_template.md`; Azure Repos uses `.azuredevops/pull_request_template.md`. Follow customer requirements for storage of approved sanitized specs. Branch `feature/INC-...-US-...` from current main, one bounded change per PR. Ask Claude to summarize requirement IDs, code diff, actual tests/skips, runtime risks, migration and rollback. Human reviews before commit/push.

## 3. Continuous Integration: two concrete implementations

| Check | GitHub | Azure Repos |
|---|---|---|
| Pipeline | `.github/workflows/ci.yml` | `azure-pipelines.yml` |
| Trigger | PR and main push | main push; PR validation via required Azure Repos branch policy |
| Runtime | Python 3.11 / Java 17 | UsePythonVersion@0 / JavaToolInstaller@0 |
| Reference tests | strict Spark, Delta for Azure, notebook execution, metadata | same commands translated from selected profile |
| IaC | pinned setup-terraform; init -backend=false and validate | Linux x64 Terraform 1.10.5 downloaded from HashiCorp, exact SHA-256 checked, init -backend=false and validate |
| Artifact | `engineering-build` GitHub artifact | `engineering-build` Pipeline Artifact |
| Commit binding | `dist/release-binding.json` | same |

Both run bounded secret/action-pin check and publish `dist/` only on success. A hash binds bytes to the recorded Git revision; not a signature. The original factory also has broader supply-chain and attestation examples; customer CI is not a full vulnerability scan. GitHub workflow actions are SHA-pinned; Azure Pipelines built-in task majors are managed by Azure DevOps, not pinned to source SHA. Python dependency ranges and provider downloads still require customer lockfiles, approved mirror and SBOM policies. The new optional knowledge Terraform root is validated when infrastructure strategy is Terraform. Reference CI can still validate original profile Terraform even for customer-managed infrastructure; validation does not deploy. ADO Linux x64 agent must have network access to the package and provider repositories; use approved agent image/mirror if unavailable. No cloud credentials in PR builds.

### GitHub Actions steps

1. Settings → Actions: allow approved pinned actions; set workflow token default read-only. Configure branch protection/rulesets for `main` with PR, reviewers, required actual check `validate`, no direct pushes/force pushes; check plan entitlement. Protect `.github/workflows`, acceptance tests, IaC, and security configuration via CODEOWNERS and independent review.
2. Push reviewed baseline; open Actions and inspect `Validate selected project`. Check every step and skipped tests; do not override failures. Download `engineering-build` from the exact successful run. `release-binding.json` contains the Git SHA and hashes; verify in a checkout of the exact reviewed commit with `python -m scripts.delivery_artifact verify --directory <download-folder> --revision <commit-sha>`.
3. For CD configure protected GitHub Environment `knowledge-dev` only for optional Search lab, restricted branch `main`, required reviewer and isolated self-hosted runner. Configure Entra federated identity with repository/environment subject and restricted roles. Set environment variables `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID`, `SEARCH_SERVICE`; do not store tokens. Separate runtime identity from deployment identity. Never expose a private runner to untrusted PRs.

### Azure DevOps steps

1. Create private Azure Repos Git repository. In Pipelines → New pipeline choose Azure Repos Git and **Existing Azure Pipelines YAML file**, `azure-pipelines.yml`. The CI YAML uses `pr: none`: Azure Repos pull request validation must be configured as a branch policy, not YAML PR triggers. In Repos → Branches → main → Branch policies, require reviewers, build validation (select this CI pipeline), comment resolution and restrictions according to customer policy. Configure only approved pipelines/agent pools and limit job authorization to project/repo.
2. Run the pipeline, inspect each Bash step and Pipeline Artifact `engineering-build`. Verify artifact and Git SHA exactly as for GitHub. Hosted build agents need Python/Java, `curl`, `sha256sum` and `unzip`; native Terraform provider downloads need allowed network. Hash pin is from https://releases.hashicorp.com/terraform/1.10.5/terraform_1.10.5_SHA256SUMS (Linux amd64); no install on user's computer.
3. For the optional controlled Search release create a separate pipeline from `azure-pipelines-knowledge-dev.yml`; it has no automatic trigger. Create environment `knowledge-dev`, add **Approvals and checks** in the UI, branch control, exclusive lock as needed; approve only the reviewed run. Create dedicated pool `knowledge-dev` with private network connectivity and Python 3.11/Azure CLI. Under Project settings → Service connections create ARM workload identity federation connection `dea-knowledge-dev-wif`, authorize only this pipeline, use restricted role assignments and current Microsoft Entra issuer guidance. Set protected variable `SEARCH_SERVICE`. No PAT/client secret in YAML. ADO environment checks are configured outside YAML. Do not grant the service connection to all pipelines.

## 4. Controlled CD: what is executable today

Every chosen provider emits CI and versioned build artifacts (except `existing`, where you retain the customer pipeline). An optional new, manual-queue DEV Search release exists for all three Azure profiles when `controlled` is selected; it builds synthetic index definitions on an unprivileged agent, tests them, packages the index/upload/report/manifest, transfers that exact artifact into an approved deployment job, verifies the bytes again, then uses federated Azure identity to create a **new revision-specific DEV index** and push synthetic documents. It checks document upload results and synthetic permission filters. No alias switch, no UAT/PROD promotion and no existing index overwrite. This is a working *code path* with mocked transport tests, not cloud certification. Set approvals and private DNS/network reachability before enabling; actual run costs money. On partial failure keep the old index active; inspect the new index with the operator; never blind retry or auto-delete. Do not route end users to a synthetic index. Real SharePoint ingestion and production search authorization require separate engineering. See [Microsoft foundation guide](microsoft-data-ai-foundation-guide.md).

| Profile | Native application / infrastructure delivery status |
|---|---|
| AWS Glue | GitHub choice retains existing manual Terraform workflow for DEV/UAT; PROD apply blocked. ADO choice has CI artifacts; no new AWS service connection/apply automation. Human plans/applies under customer control. |
| Azure Databricks | Build wheel + Bundle. Approved operator binds actual DEV workspace, catalog, compute, runtime principal; uses `databricks bundle validate -t dev` and authorized `databricks bundle deploy -t dev`. Current Bundle builds wheel from reviewed source; compare exact output hash to CI wheel, do not claim vendor-side artifact attestation. |
| Microsoft Fabric | REST definitions for Lakehouse, then notebooks, then pipeline with actual returned IDs; approved operator submits, polls LRO, validates workspace identity. Create-only, no safe general update/rollback automation. Use customer-approved Fabric Git integration/deployment pipelines if available. |
| Azure Native | Terraform reference and offline `scripts.azure_native_release` REST definitions for Synapse notebooks, linked service, ADF pipeline; operator reviews actual targets and PUT replacement risk; submit in documented order, inspect actual state and run via broker. ADF ARM export/validation may be integrated using official Microsoft utilities for real client ADF projects. |

RC5 deliberately does not implement a universal CD driver that can deploy arbitrary client code to every provider. Native data pipeline publication is still operator-mediated (or existing customer CD). Do not interpret `controlled` as automatic deploy on every PR. Infrastructure apply is separate and requires exact plan review, protected remote state and an isolated privileged identity; no Azure apply in these new workflows. Existing AWS workflow has its own safeguards and should be revised to enforce plan review before apply at customer level.

## 5. Daily engineering loop and promotion

For each approved story: work on feature branch; run unit tests; PR and CI; review changed data contracts and build; operator publishes the reviewed revision in DEV and records provider asset IDs and revision. Use `scripts.dev_run prepare/start/observe` for an authorized registered DEV workload, then independently read physical data, reconcile, inspect permissions and verify replay. Repeat until story accepted; pipeline and use-case checks still required. CI success does not approve any gate. Keep UAT/PROD credentials outside Claude. G5 needs independent acceptance and UAT where specified; G6 prepares promotion. Promote the exact approved version, environment bindings and migration plan; capture evidence, rollback version, state/checkpoint strategy and operational owner. For Search rollback, keep previous index until separately approved alias/application switch; for data pipelines avoid blindly reverting schema, state or watermarks. Rehearse rollback and recovery with synthetic or authorized data.

Official references (checked during implementation, exact remote services not executed):
- https://learn.microsoft.com/azure/devops/pipelines/process/approvals
- https://learn.microsoft.com/azure/devops/pipelines/release/configure-workload-identity
- https://learn.microsoft.com/azure/data-factory/continuous-integration-delivery-improvements
- https://docs.github.com/actions/deployment/security-hardening-your-deployments/configuring-openid-connect-in-azure
