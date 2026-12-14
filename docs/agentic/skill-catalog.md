# Skill catalog

## RC9.1 — Trabajar conversando con Claude

El flujo principal es lenguaje natural. Abre la misma raíz de la instancia y explica tu objetivo; Claude consulta el estado, elige agentes/skills y ejecuta los scripts permitidos mediante el runner del proyecto. Los bloques CLI son referencias técnicas, salvo los pasos señalados como humanos (aprobación, activación, sincronización, registro, actualización, publicación y DEV autorizado). No los memorices ni los ejecutes rutinariamente. Consulta [Conversational Playbook](conversational-playbook.md). Si el guard bloquea una acción, no lo eludas.

**Ejemplo de prompt:** «Selecciona las skills adecuadas para esta solicitud; utiliza únicamente las necesarias».


Canonical instructions under `.claude/skills/`; Claude Code adapters delegate to them.

| Skill | Role | Stage | Output |
|---|---|---|---|
| `discovery-assessment` | business-analyst | G0 | sources.yaml, gaps.yaml; discovery-assessment.md |
| `requirements-engineering` | business-analyst | G1 | requirements.yaml; requirements-summary.md |
| `extract-business-rules` | business-analyst | G1 | rules.yaml |
| `analyze-source-system` | data-engineer | G2 | datasets.yaml (source entries); source-inventory.md |
| `create-source-target-mapping` | data-engineer | G2 | mappings.yaml; update datasets.yaml |
| `architecture-review` | data-architect | G2 | architecture-review.md; gaps.yaml updates; proposed ADRs |
| `create-adr` | data-architect | G2 | adr/ADR-NNN-title.md |
| `generate-backlog` | delivery-planner | G3 | stories.yaml; backlog.md |
| `analyze-dependencies` | delivery-planner | G3 | dependencies.md; updates to stories.yaml |
| `create-implementation-plan` | delivery-planner | G3 | implementation-plan.md; status.md; stories.yaml readiness updates |
| `generate-test-cases` | qa-engineer | G2/G3 | test-cases.yaml |
| `validate-traceability` | qa-engineer | G1–G5 | traceability-report.md |
| `review-definition-of-done` | qa-engineer | G4/G5 | definition-of-done-review.md; evidence.yaml updates |
| `create-data-pipeline` | data-engineer | G4 | See canonical procedure |
| `create-terraform-module` | cloud-infrastructure | G4 | See canonical procedure |
| `create-data-contract` | data-architect | G2 | See canonical procedure |
| `review-security` | security-reviewer | G2/G5 | See canonical procedure |
| `review-data-quality` | qa-engineer | G4/G5 | See canonical procedure |

## v0.3 — Advanced Data Engineering

| Skill | Role | Stage | Output |
|---|---|---|---|
| `create-use-case` | business-analyst | G1/G2 | use-cases.yaml and scope links |
| `data-profiling` | data-engineer | G2 (optional G0) | local aggregate profile and gaps |
| `create-exploration-notebook` | data-engineer | G2/G4/G5 optional | reusable local notebook |
| `create-pyspark-transformation` | data-engineer | G4 | reusable PySpark functions, tests |
| `create-sql-transformation` | data-engineer | G4 | reviewed SQL, bundle and tests |
| `validate-transformation` | qa-engineer | G4/G5 | independent tests, reconciliation and evidence |
| `optimize-spark-job` | data-engineer | G4/G5 optional | measured or explicitly unmeasured assessment |

## v0.5 — profile-specific skills
Originally 25 common skills; RC8 installs 46 common skills in every generated workspace. Only selected-profile skills are added from the pack. In the factory none of the provider skills are active. Use `python -m scripts.profile skills --gate G4` and read the selected profile README for the full list and evidence requirements. Each own skill has one native Claude definition. Databricks external skills are optional imports under the selected profile, with a human-reviewed hash lock.

## RC6 cross-cutting knowledge skills

| Skill | Responsibility |
|---|---|
| `kb-ingest` | Ingest authorized project files, emails, chats, transcripts or manual information as source-backed candidates. |
| `kb-search` | Search confirmed project knowledge with evidence; candidates only when explicitly requested. |
| `kb-context` | Retrieve a bounded knowledge context for the current gate and increment. |
| `kb-review` | Prepare review packets for knowledge records, conflicts and document changes; never approve. |
| `kb-sync` | Prepare synchronization of an approved narrative patch; human applies it. |
| `kb-status` | Report current project knowledge counts, unresolved conflicts and change state. |
| `kb-audit` | Audit source/record integrity and narrative document drift. |
| `kb-rebuild` | Rebuild disposable SQLite full-text index from the canonical private ledger. |
| `kb-export` | Prepare an authorized export of confirmed knowledge; human executes it. |

## RC7 Project Bootstrap (37 common skills total)

| Skill | Responsibility |
|---|---|
| `dea-init` | Factory-only neutral preview/explicit confirmation/create; does not activate. |
| `dea-start` | Read-only persisted state briefing; no automatic work. |
| `dea-doctor` | Read-only environment, dependency and hook diagnostics. |

[Bootstrap guide](project-bootstrap-guide.md). All three adapters are manually invoked; `dea-init` refuses customer workspaces.

## RC8 Shared Workspace (46 common skills total)

`dea-status`, `dea-version`, `dea-diff`, `dea-activate`, `dea-update`, `dea-create-agent`, `dea-create-skill`, `dea-extensions`, `dea-contribute`. All manual. Lifecycle writes require a separate human terminal; local extensions cannot override core names. See [Shared Workspace Guide](shared-workspace-guide.md).

## RC9.2 — Agentic Observability Engineering

| Skill | Stage | Purpose |
|---|---|---|
| `observability-assessment` | Global Discovery / G0–G1 | Identify operational logging, audit, freshness, data quality, monitoring and retention requirements from authorized project knowledge. |
| `observability-design` | Global Inception / G2 | Design client-specific logging, monitoring and audit architecture, including persistence and ingestion trade-offs. |
| `operational-event-modeling` | Inception / G2 | Define a project operational event contract, IDs, taxonomy and correlation; map native events without recording secrets. |
| `pipeline-instrumentation` | G2 design / G4 ready story only | Integrate the approved observability design into pipelines, jobs, notebooks or services with local tests. |
| `monitoring-and-alerting` | G2–G3 design / G4 ready story | Design and prepare operational metrics, dashboards, freshness and alerting with named owners. |
| `observability-testing` | G2/G3 test design / G4–G6 review | Review observability evidence, schema, correlation, reliability, redaction and failure semantics. |
| `incident-analysis` | G4–G6 / operations consultation | Analyze authorized operational evidence and correlate incidents without accessing live cloud or changing production. |

53 common skills and 12 common roles; platform-specific skills remain unchanged.
