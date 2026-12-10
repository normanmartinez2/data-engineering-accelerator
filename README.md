# Data Engineering Accelerator v0.5.0

**Cloud-neutral factory · Codex + Claude Code · Spec-Driven Agentic SDLC**

One reusable product, one self-contained repository per customer project. No default cloud. Select cloud and platform when initializing. No parallel version directories, incremental packages or automatic deployments. The same Core, workpack, 25 common skills, eight roles and G0–G6 gates apply to all profiles.

| Cloud | Platform | Profile | Availability |
|---|---|---|---|
| AWS | Glue | aws-glue | Original reference IaC/runtime, not cloud-certified |
| Azure | Native (ADF + Synapse Spark) | azure-native | Engineering starter |
| Azure/Microsoft | Fabric | azure-fabric | Engineering starter |
| Azure | Databricks | azure-databricks | Engineering starter |

Azure starters include profile skills, source templates, draft plans, local validation/build and common synthetic tests. They do **not** provision infrastructure or supply validated deployment definitions. External Databricks skills are candidate-only. No platform is production-certified.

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
python -m scripts.validate_agentic --project docs/project
python -m pytest -ra
```
Python 3.11, Java 17 and local PySpark 3.5.4 for synthetic example; validate target runtime independently. Setup downloads packages only. Both assistants must be separately installed and authenticated. For build/profile demo: `python -m scripts.profile run validate-metadata`, `python -m scripts.profile run build`, `python -m scripts.profile run run-local`. These commands are local only. `REQUIRE_SPARK=1` for mandatory tests. AWS deployment prerequisites are specific to its profile; no active deploy workflow for Azure starters. Do not deploy without explicit human authorization.

## 3. Deliver a project
Start with [End-to-End Delivery Guide](docs/agentic/end-to-end-delivery-guide.md) (Spanish, both assistants, all four profiles), [Technology Profile Guide](docs/agentic/technology-profile-guide.md), [Transformation Engineering Guide](docs/agentic/transformation-engineering-guide.md), `AGENTS.md`/`CLAUDE.md` and selected `profiles/<id>/README.md`. Copy authorized originals to `docs/discovery/inputs/`, begin G0 from `docs/agentic/prompts/start-discovery.md`, and stop for human review. Do not confuse the synthetic UC-001 with customer scope. Workpack and raw inputs are private by default; review Git files and create baseline only after approval. No gate self-approval. Core contracts, tests, code and decisions are shared by both assistants.

## 4. Repository architecture
Factory: `.agents/skills/` (common), `.claude/`, `.codex/`, `docs/`, `src/datalake/`, `src/sql/`, `notebooks/`, `scripts/`, `profiles/<id>/assets/`. Profile selection uses a strict local registry. Project: same shared paths plus only selected platform infrastructure/runtime/skills, metadata and workflow templates; `config/project-profile.yaml` is the selected candidate, `PROJECT.md` records context. All actual resource ownership, networking, data format, governance and runtime choices are confirmed in G2.

## 5. Governance and limits
Git and SemVer manage version history; preserve original docs and evidence. No deletion, overwrites, cloud writes, compute creation, external skill installation or pushes without approval. Local tests do not demonstrate cloud readiness. Review licenses before commercial use. See `CHANGELOG.md`, `VALIDATION.md` and profile-specific limitations. No autonomous orchestration, broad multi-pipeline generator, cloud provisioning of Azure starters or production certification in this version.
