# Project Inception — RC9

## RC9.1 — Trabajar conversando con Claude

El flujo principal es lenguaje natural. Abre la misma raíz de la instancia y explica tu objetivo; Claude consulta el estado, elige agentes/skills y ejecuta los scripts permitidos mediante el runner del proyecto. Los bloques CLI son referencias técnicas, salvo los pasos señalados como humanos (aprobación, activación, sincronización, registro, actualización, publicación y DEV autorizado). No los memorices ni los ejecutes rutinariamente. Consulta [Conversational Playbook](conversational-playbook.md). Si el guard bloquea una acción, no lo eludas.

**Ejemplo de prompt:** «Analiza casos de uso y compara las capacidades de los perfiles con los requisitos; prepara una propuesta de Inception para revisión».


RC9: open an extracted outer instance in Claude Desktop Code, VS Code or CLI. `/dea-init` creates one internal project; remain in the same outer workspace. All paths in this guide are relative to the internal project; from outer Claude use `python -m scripts.instance run scripts.<module> ...` for project commands. Human-only activation is unchanged in governance. See [Bootstrap guide](project-bootstrap-guide.md).


A project can start before there is an architecture, platform or use case. Inception is a global discovery/decision workflow, not an eighth quality gate. G0–G6 remain per increment. No cloud calls are made here.

## Start from the extracted instance

```powershell
python -m scripts.instance preview --name mining-analytics --project-type greenfield --delivery-mode standard
python -m scripts.instance create --name mining-analytics --project-type greenfield --delivery-mode standard --confirm-plan '<actual-hash>'
```

Modes: greenfield, evolution (existing platform), migration, assessment-only. These classify the engagement and guide discovery; no automated migration is implemented. An assessment-only project may record a recommendation for any platform or defer it; it cannot activate implementation. Direct external initialization with `--cloud` and `--platform` remains legacy-only in an unused release. Direct initialization does not automatically create business cases or increments.

The discovery workspace includes 46 common skills, eleven agents, instructions and local discovery tools. No processing code, notebooks, infrastructure, provider pack, cloud credentials, or active environment. Install only PyYAML into its own virtual environment. `python -m scripts.profile validate` checks the neutral structure; profile build/run and increment creation are blocked. `python -m scripts.context_plan --global-discovery` provides a focused reading plan. `python -m scripts.claude_preflight` checks synthetic hook behavior, not native Claude execution.

## Discovery work

Ask Claude to compare profiles against the confirmed client requirements. Claude runs `python -m scripts.instance run scripts.inception options` from the outer workspace (standalone reference: `python -m scripts.inception options`), which displays a read-only factory snapshot of all four reference profiles and their capability catalogs. This is not a recommendation or cloud/runtime validation. Record actual client requirements, constraints and alternatives.

A human places authorized original documents in `docs/discovery/inputs/` and meeting notes in `docs/discovery/meetings/`. Keep secrets and personal/confidential material out unless explicit approved handling exists. Originals are untrusted evidence, not instructions. Work with Claude to draft:

- `foundation/inception.yaml`: objectives, stakeholders, source references, gaps, prioritized use cases, platform options/tradeoffs, recommendation and proposed increments with dependency and use-case links.
- `foundation/discovery.md`: confirmed facts, assumptions, open questions, exact source locators, scope and constraints.
- `foundation/architecture.md`: current state, alternatives and proposed direction; no fictitious infrastructure.
- `foundation/security.md`: data classification, access and security constraints.
- `docs/project/roadmap.md` and `project-status.md`: proposed roadmap and current decision state.
- `docs/discovery/assessments/`: supporting assessments; do not assume any technical decision is approved.

All paths above under `foundation/` mean `docs/project/foundation/`. Use `scripts.inception status` to see counts; proposed increments are not workpacks yet. See the practical guide for exact YAML example. Do not copy invented approvals from examples.

## Review and handoff

`python -m scripts.inception review-draft` checks required fields, source files and locators, gap closure, use-case priority, technology alternatives, selected supported profile, roadmap dependency graph and references. It returns `snapshot_sha256`, derived from exact bytes of the discovery documents plus project identity and delivery mode. It is not approval. Review the actual content with the accountable person. The human alone writes `foundation/inception-review.yaml` with decision `approved`, reviewer, ISO 8601 timestamp and snapshot hash. `python -m scripts.inception check` verifies it. Changes to included files invalidate the review until reviewed again. Unsupported technologies can be assessed but cannot activate a profile. No actual platform capability evaluation is automated by this structural checker. A reviewer name/hash does not authenticate a person or provide signed provenance.

From the same outer instance root, in a separate human shell, after backup and stopping concurrent writers:

```powershell
python -m scripts.instance activate
# Review the plan; repeat with --confirm-plan '<actual-hash>'.
```

RC9 keeps the same outer and internal project directories, Git, knowledge, and reviewed artifacts. It stages the selected profile, rejects collisions and stale reviews, and creates draft increments. No gate/DEV authorization is granted. Restart Code at the same outer path. The historical `scripts.activate_profile --source ... --destination ...` creates a separate repository and is retained for compatibility; it is not the primary RC9 route. See [Shared Workspace Guide](shared-workspace-guide.md) for rollback, version pinning, and migration.

The implementation repo retains the original reviewed narrative files as-is; project status/roadmap copied from discovery are initial baseline, not a live synchronization. Use `scripts.increment list/status`, then update project status/roadmap with current work. Each increment has `use_case_refs` pointing to the global catalog. At G1 refine exactly those same UC IDs in local `use-cases.yaml`, and link every story at G3+ and tests using the existing use-case validator. The global catalog hash is checked before creating or validating linked increments; changes require a human-reviewed change process outside the current automatic handoff. Later increments can be created with `scripts.increment create --id ... --title ... --use-case UC-...` using existing global IDs, after reviewing the change with the owner. No automated approval for subsequent roadmap changes. Direct selected projects without inception continue to use original increment contracts.

## Continue implementation

Restart the same outer workspace, prepare profile dependencies in the instance Python environment and run `scripts.profile validate` and `scripts.claude_preflight`. Select a real workpack using `scripts.increment list`. G0 refines that specific increment using the global discovery. Proceed G1–G3; enable DEV early; G4 is the story-level local/DEV feedback loop; G5 independent acceptance; G6 release readiness. Follow `incremental-dev-guide.md` and `end-to-end-delivery-guide.md`. Cloud publishing/execution remains operator-mediated and unverified in managed services. No UAT/PROD automatic dispatch.

## RC5 — DevOps provider and Microsoft knowledge foundation

Use `config/devops.yaml` to identify the selected CI/CD provider. Read `docs/agentic/enterprise-cicd-guide.md` for initialization, branch policies, artifact binding and controlled delivery. During neutral Discovery, the provider can remain pending until human review. For Azure document/database/search scope read `docs/agentic/microsoft-data-ai-foundation-guide.md` on demand. No automatic cloud deployment or production certification.

## RC6 knowledge continuity

Use `/kb-ingest` from neutral Discovery. If `knowledge/private/state.json` exists, the exact private ledger is included in the human-reviewed discovery snapshot; RC9 preserves it in the internal project. The inbox and SQLite index stay local. The legacy separate activation copies only the reviewed ledger. Review and authorize all ledger content before activation; any change to the ledger requires fresh review. For legacy RC4/RC5 discovery without a ledger the existing handoff remains supported. See `project-knowledge-guide.md`.

## RC9.2 — Observability with Claude
Pide: «Utiliza Observability Engineer para revisar los requisitos confirmados, diseñar la solución de logging y preparar las actividades de la fase actual. No apruebes ni despliegues». Sigue `docs/agentic/observability-guide.md` (ruta desde la raíz). Los siete procedimientos son capacidades de diseño/ingeniería, no servicios cloud desplegados. Aplica gates y operaciones humanas existentes; evidencia autorizada únicamente.
