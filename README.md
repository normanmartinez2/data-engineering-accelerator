# Enterprise Agentic Data Engineering Accelerator v1.0.0-rc9.2

> **RC9.1 — variante candidata Python 3.14:** se amplía el rango declarado para instalación, actualización, Bootstrap, doctor, Knowledge Base y herramientas estructurales. La ejecución real en Python 3.14.6/Windows todavía debe validarse. No se modifica la versión de Python del runtime físico Spark/Glue/Delta (3.11). Las dependencias opcionales pueden requerir su propio entorno. Las pruebas anteriores de RC9.1 corresponden a Python 3.13.5 y no certifican esta variante. Los proyectos ya generados conservan su propio `pyproject.toml` de negocio.

**RC9.2 Conversational-first + Agentic Observability:** work with Claude in natural language; slash commands are optional shortcuts except explicit bootstrap. Routine Python queries are internal. See [Conversational Playbook](docs/agentic/conversational-playbook.md). Incremental upgrade uses a separate human-run package; no plugin, no change to approvals.

**Release candidate — no cloud or native Claude Code certification yet.** See [enterprise release verification](docs/agentic/enterprise-release-guide.md).

**Self-contained instance · Claude Code · Spec-Driven Agentic SDLC**

One reusable product, one extracted instance per customer project. No default cloud. Initialize an internal neutral child and keep the same outer Claude workspace across Discovery and implementation. Git is optional. Standalone external generation remains a legacy compatibility route. No automatic deployments. The same Core, workpack, 53 common skills, twelve roles and G0–G6 gates apply to all profiles.

| Cloud | Platform | Profile | Availability |
|---|---|---|---|
| AWS | Glue | aws-glue | Original reference IaC/runtime, not cloud-certified |
| Azure | Native (ADF + Synapse Spark) | azure-native | Reference ADLS / ADF / Synapse / Terraform; runtime unverified |
| Azure/Microsoft | Fabric | azure-fabric | Reference implementation (runtime unverified) |
| Azure | Databricks | azure-databricks | Reference IaC, Delta workload and Bundle; runtime validation pending |

All four profiles now supply reference implementations. Azure Native provides AzureRM infrastructure, Synapse Spark Delta notebooks, an ADF pipeline and offline REST request rendering. It does not deploy resources; provider and cloud execution validation remain pending. Databricks includes a commit-pinned, human-reviewed skill importer; official skills are not bundled or installed by initialization. No platform is production-certified.

## Start here — RC9 Self-Contained Project Accelerator

Extract the reviewed ZIP into `C:\dev\miproyecto\data-engineering-accelerator` and open **that exact root** in Claude Desktop Code, VS Code + Claude Code, or CLI. No external factory, plugin, marketplace or Git required. Python 3.11 recommended (3.12–3.13 structural); use `python -m pip install -e ".[verification]"` in a venv, ensure the host uses the same PATH Python.

```text
/dea-doctor
/dea-init
/dea-start
```

Provide a project code, type and delivery mode. After preview and human confirmation, `mining-analytics/` is created **inside the extracted instance**. Stay in the same outer workspace. All client paths are under that child; all project Python commands in Claude use `python -m scripts.instance run scripts.<module> ...`. Human-only activation uses `python -m scripts.instance activate` then `--confirm-plan` with the reviewed hash, from the outer human terminal. Restart Code at the same outer root. For a new customer extract another copy of the ZIP. Git optional for the child only, never publish the outer workspace. See [Bootstrap](docs/agentic/project-bootstrap-guide.md), [Instance guide](docs/agentic/self-contained-instance-guide.md), [Workspace & version management](docs/agentic/shared-workspace-guide.md). No native host or cloud certification.

CLI alternative, from the same outer directory:

```powershell
python -m scripts.instance preview --name mining-analytics
python -m scripts.instance create --name mining-analytics --confirm-plan '<actual-hash>'
python -m scripts.instance start
```

The following external initializer, direct profile route and browser wizard are legacy compatibility for a separate, unbound distribution, not the RC9 recommended flow. In an initialized instance use `scripts.instance`. See [Project Inception](docs/agentic/project-inception-guide.md) for neutral assessment, reviewed profile and assessment-only restrictions.

## 1. Initialize a new project from the factory (PowerShell)
```powershell
cd C:\dev\data-engineering-accelerator
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install "PyYAML>=6,<7"
.\.venv\Scripts\python.exe -m scripts.profile list
.\.venv\Scripts\python.exe -m scripts.init_project
```
Or explicitly:
```powershell
.\.venv\Scripts\python.exe -m scripts.init_project --name retail-fabric --cloud azure --platform fabric --destination C:\dev\retail-fabric --dry-run
.\.venv\Scripts\python.exe -m scripts.init_project --name retail-fabric --cloud azure --platform fabric --destination C:\dev\retail-fabric
```
Select `aws/glue`, `azure/native`, `azure/fabric` or `azure/databricks`. Use new independent destination; the factory never overwrites it or creates Git/remote/cloud resources. If `workspace: project` already exists, skip initialization and use that single repo. A generated customer repo does not contain the factory initializer or other provider packs.

## 2. Open and validate the selected project
```powershell
cd C:\dev\retail-fabric
code .
.\scripts\setup.ps1
.\.venv\Scripts\Activate.ps1
python -m scripts.profile show
python -m scripts.profile validate
python -m scripts.profile skills --gate G0
python -m scripts.increment list
# Direct route only: create a draft for the actual reviewed scope.
python -m scripts.context_plan --increment INC-001-customers --gate G0
python -m pytest -ra
```
Python 3.11, Java 17 and local PySpark 3.5.4 for synthetic example; validate target runtime independently. Setup downloads packages only. Claude Code must be installed and authenticated. For build/profile demo: `python -m scripts.profile run validate-metadata`, `python -m scripts.profile run build`, `python -m scripts.profile run run-local`. These commands are local only. `REQUIRE_SPARK=1` for mandatory tests. AWS deployment prerequisites are specific to its profile; no active deploy workflow for Microsoft profiles. Do not deploy without explicit human authorization.

## 3. Deliver a project
Start with [End-to-End Delivery Guide](docs/agentic/end-to-end-delivery-guide.md) (Spanish, Claude Code, all four profiles), [Technology Profile Guide](docs/agentic/technology-profile-guide.md), [Transformation Engineering Guide](docs/agentic/transformation-engineering-guide.md), `CLAUDE.md` and selected `profiles/<id>/README.md`. Copy authorized originals to `docs/discovery/inputs/`, begin G0 from `docs/agentic/prompts/start-discovery.md`, and stop for human review. Do not confuse the synthetic UC-001 with customer scope. Workpack and raw inputs are private by default; review Git files and create baseline only after approval. No gate self-approval. Core contracts, tests, code and decisions are available to Claude Code.

## 4. Repository architecture
Factory: `.claude/skills/` (common), `.claude/`, `docs/`, `src/datalake/`, `src/sql/`, `notebooks/`, `scripts/`, `profiles/<id>/assets/`. Profile selection uses a strict local registry. Project: same shared paths plus only selected platform infrastructure/runtime/skills, metadata and workflow templates; `config/project-profile.yaml` is the selected candidate, `PROJECT.md` records context. All actual resource ownership, networking, data format, governance and runtime choices are confirmed in G2.

## 5. Governance and limits
Git and SemVer manage version history; preserve original docs and evidence. No deletion, overwrites, cloud writes, compute creation, external skill installation or pushes without approval. Local tests do not demonstrate cloud readiness. Review licenses before commercial use. See `CHANGELOG.md`, `VALIDATION.md` and profile-specific limitations. No autonomous agent orchestration, automatic cloud DAG generation, automated cloud provisioning or production certification in this version.

## v0.5.3 execution and evidence

Use `python -m scripts.context_plan --increment INC-001-customers --gate G0` in a generated project; select only task-specific skills and role. See `docs/standards/context-loading.md` and `docs/standards/agent-guardrails.md`. One active guide; history is audit-only. Builds now use canonical UTF-8 LF and stored ZIP entries, with a binary manifest and content manifest. Older compressed ZIP hashes are deliberately not the new binary baseline. No cloud certification is implied by local build.

## Native session preflight and capability design

From the selected project after activating Python 3.11, run `python -m scripts.security_policy`, `python -m scripts.claude_preflight`, then `claude` (or `python -m scripts.claude_preflight --launch` for native executable). MCP is denied by default. For G2 see `docs/standards/capabilities.md`. Native engineering certification including a new customer/orders join exercise and context measurement protocol: `docs/agentic/assistant-runtime-validation.md`. No native assistant certification is claimed.

### Physical execution evidence (v0.5.3)

The synthetic Customer Order Analytics lab now has an independent QA-only Parquet verifier. Complete the candidate with Claude under G0–G4, review and commit it, then use the human-run `python -m scripts.validate_execution run --destination <new-external-path>` and `verify --run-dir <path>` in the generated AWS project. It checks actual schemas/records, quarantine, reconciliation, decimal revenue, replay and execution-receipt integrity. Summary-only checking is diagnostic (`check-summary`). See [runbook](docs/agentic/assistant-runtime-validation.md) section D. Candidate implementation, strict Spark, actual Parquet validation, Terraform and native Claude certification must be executed in the supported environment; no automatic approval or cloud deployment.

## v0.6 — Azure Databricks reference

Initialize `--cloud azure --platform databricks`. Read [selected profile runbook](profiles/azure-databricks/README.md) for wheel build, local Delta replay, separate AzureRM/Unity Catalog Terraform roots, Lakeflow Jobs Bundle, independent QA and reviewed official skills. DEV/UAT only; no cloud provisioning, runtime certification or native Claude execution claimed. Existing AWS certification lab remains separate.

## v0.7 — Capability-driven incremental engineering

Choose `--delivery-mode lightweight|standard|enterprise` at initialization (explicit CLI defaults to standard; wizard asks). Review `python -m scripts.delivery_mode` and run the unchanged gate checks; enterprise requires additional narratives. Lightweight groups review sessions, never skips approvals.

The bounded local metadata engine executes four dependent pipelines with SQLite transactions and ordered microbatches. Plan `python -m scripts.pipeline_plan --manifest pipelines/examples/retail-incremental.yaml --profile azure-databricks --target delta --require-reference`. In a generated project run `python -m scripts.run_incremental --manifest pipelines/examples/retail-incremental.yaml --batch data/samples/incremental/batch-1.json --state data/local/retail.sqlite`, then batches 2 and 3. Read actual state with `python -m scripts.inspect_incremental --state data/local/retail.sqlite --include-rows` (synthetic only). See [guide](docs/agentic/capability-driven-engineering.md). Delta MERGE lab is Databricks-only and requires real Delta runtime; no new cloud Job or production incremental delivery is claimed.

## Fabric v0.8 reference
Select `azure/fabric` for a dedicated OneLake Lakehouse snapshot reference with three notebooks, Data Factory pipeline request rendering, Delta local lab and independent QA. Runtime/cloud not certified; no automatic deployment. See selected profile README.

## RC3 local verification
Install `python -m pip install -e '.[verification]'` in an isolated environment, then `python -m scripts.release_check matrix --tier local --destination <new-directory>` and `python -m scripts.release_check audit --destination <that-directory>`. For a byte-preserving proof package use `python -m scripts.evidence_archive --source <that-directory> --output <new-zip>`. Factory tooling metadata allows Python 3.11–3.14; Python 3.11/Java 17 is still required for physical processing. See the [release guide](docs/agentic/enterprise-release-guide.md) for precise limitations and the non-Retail probe. No cloud deployment or enterprise approval.

## Start incremental development
[Practical guide](docs/agentic/end-to-end-delivery-guide.md) · [DEV operator contract](docs/agentic/incremental-dev-guide.md). DEV tests happen inside G4, with independent increment approvals, scoped authorizations and QA. Existing workloads are published by a human operator; the broker does not deploy.

## RC5 — DevOps provider and Microsoft knowledge foundation

Use `config/devops.yaml` to identify the selected CI/CD provider. Read `docs/agentic/enterprise-cicd-guide.md` for initialization, branch policies, artifact binding and controlled delivery. During neutral Discovery, the provider can remain pending until human review. For Azure document/database/search scope read `docs/agentic/microsoft-data-ai-foundation-guide.md` on demand. No automatic cloud deployment or production certification.

## Additional setup options

- Optionally run the legacy-compatible local [Project Setup Wizard](PROJECT-WIZARD.md) to choose neutral Discovery or a data profile and a CI/CD provider independently. `--cicd-provider github|azure-devops|existing|pending` (pending Discovery only).
- [Practical delivery guide (Spanish)](docs/agentic/practical-delivery-guide.md), [Enterprise CI/CD](docs/agentic/enterprise-cicd-guide.md), [Microsoft Data & AI Foundation](docs/agentic/microsoft-data-ai-foundation-guide.md).
- Azure profiles export an optional knowledge workload reference; the synthetic local lab does not require cloud. Only the optional Search DEV release is newly automated; native pipeline publication and production promotion remain separately authorized.

### Interactive RC9 guide
Open `Data_Engineering_Accelerator_RC9_Guia_Interactiva.html` offline for the Spanish field guide. Use `/dea-init` in a local Claude Desktop Code session to create neutral projects; the English browser wizard is optional. The field guide only generates commands.

## RC6 — Living Project Knowledge Base

All profiles and neutral discovery include a private local ledger, nine KB skills, three read-only subagents, SQLite FTS5 and reviewed Markdown patch workflow. Run `python -m scripts.project_kb status` from the generated project. Use `/kb-ingest` for approved files. Optional parsers: `pip install -e ".[knowledge]"` in an implementation project. Human review, sync and revalidation are separate. See [Project Knowledge Guide](docs/agentic/project-knowledge-guide.md). No live connector, scheduler, vector search or cloud provisioning is added.

## RC9.2 — Observability with Claude
Pide: «Utiliza Observability Engineer para revisar los requisitos confirmados, diseñar la solución de logging y preparar las actividades de la fase actual. No apruebes ni despliegues». Sigue `docs/agentic/observability-guide.md` (ruta desde la raíz). Los siete procedimientos son capacidades de diseño/ingeniería, no servicios cloud desplegados. Aplica gates y operaciones humanas existentes; evidencia autorizada únicamente.
