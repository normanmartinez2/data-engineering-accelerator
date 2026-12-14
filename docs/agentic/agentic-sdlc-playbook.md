> **RC3 precedence:** gates are increment-scoped. G2 allows separately authorized operator spikes after G0/G1; G3 defines a human-reviewed validation plan and DEV enablement; G4 iterates story → unit tests → authorized DEV → independent QA, then integration/use-case checks. G5 includes UAT if required; G6 is release readiness. Follow `incremental-dev-guide.md` for exact execution/approval contracts. Legacy examples illustrate schemas only.

## RC9.1 — Trabajar conversando con Claude

El flujo principal es lenguaje natural. Abre la misma raíz de la instancia y explica tu objetivo; Claude consulta el estado, elige agentes/skills y ejecuta los scripts permitidos mediante el runner del proyecto. Los bloques CLI son referencias técnicas, salvo los pasos señalados como humanos (aprobación, activación, sincronización, registro, actualización, publicación y DEV autorizado). No los memorices ni los ejecutes rutinariamente. Consulta [Conversational Playbook](conversational-playbook.md). Si el guard bloquea una acción, no lo eludas.

**Ejemplo de prompt:** «Dime cuál es el Gate actual, qué evidencias faltan y qué artefactos podemos preparar sin aprobarlo».


> **RC9 instance mode:** client paths and project CLI examples below are relative to the internal project. Keep the outer Code workspace open; use `python -m scripts.instance run scripts.<module> ...` from Claude (tests: `python -m scripts.instance run pytest ...`). Human-only actions, setup and Git use an independent human terminal; no Git required to bootstrap. External generation and release verification examples are legacy/synthetic standalone routes, not the RC9 default. See [Self-Contained Instance Guide](self-contained-instance-guide.md).

# Agentic SDLC playbook — shared core

## Goal
Convert original project evidence into approved, traceable engineering artifacts before writing production code. The accelerator demo is not project scope. Work incrementally by vertical slice; each increment has its own independent workpack. Start in neutral Global Discovery if technology or scope is unknown; see `project-inception-guide.md`. Claude Code can act as coordinator, never as approver. Use native skills, profile registry and workpack.

## Start
If `workspace: discovery`, follow Global Discovery and human profile activation first. The steps below apply to implementation only.
1. Copy only authorized original documents into `docs/discovery/inputs/`. Review data handling before sending content to any assistant. No source documents are needed for running the synthetic demo.
2. Open VS Code at repository root; start a new Claude Code session. Read CLAUDE.md, this playbook, `artifact-catalog.md`, `quality-gates.md` and `docs/project/increments/<INC-ID>/status.md`. Use `docs/agentic/prompts/start-discovery.md`.
3. Run only G0 (canonical `discovery-assessment`; Claude Code `/discovery-assessment`). The Business Analyst can delegate read-only analyses to Architect, Data Engineer, Security and QA; coordinator consolidates into workpack. Only assigned file owners may write. Record unknowns, no invented rules. End with a proposed decision, not a gate approval.
4. A human reviews results and explicitly records approved/rejected G0 in `gates.yaml`, with scope, reviewer, date and evidence. Only then proceed to G1. Follow `workflows/` in order. Record changes to scope and affected approvals.

## Stages
| Gate | Owner role (draft) | Main procedure | Human decision |
|---|---|---|---|
| G0 discovery | business-analyst | discovery-assessment | scope and gaps understood |
| G1 requirements | business-analyst | requirements-engineering, extract-business-rules | requirements/business rules approved |
| G2 design | data-architect | analyze-source-system, create-data-contract, create-source-target-mapping, architecture-review, create-adr, generate-test-cases | architecture, contracts, rules and pipelines agreed |
| G3 planning | delivery-planner | generate-backlog, analyze-dependencies, create-implementation-plan | first slice ready for implementation |
| G4 implementation | data-engineer, cloud-infrastructure, devops-engineer | existing implementation skills; test execution | code and evidence reviewed |
| G5 acceptance | qa-engineer, security-reviewer | review-definition-of-done, review-security, validate-traceability | functional/security acceptance |
| G6 release | devops-engineer | deployment readiness, release authority | explicit deployment permission |

## Working cycle
For every stage read actual input artifacts; run named skill, update status, use independent reviewers, run the validator (below) and present file changes, assumptions, blockers and next gate. Do not execute the next phase simply because a validator passes. The YAML files under workflows describe the orchestration; no runtime automatically reads or executes them. The coordinator must invoke skills and delegate where available; if delegation is unavailable report it and work sequentially. Run at most one writer on a given file, use worktrees if available, merge conflicts through human review. Human approval and repository branch protections are external controls.

```powershell
.\.venv\Scripts\python.exe -m scripts.validate_agentic --project docs/project/increments/<INC-ID> --gate G0
```
Without `--gate` the validator checks structure and references only; gate mode checks minimum artifacts/coverage and earlier recorded approvals, but never changes approvals or proves their authenticity. Full semantic review remains necessary. An empty workpack is valid structurally but cannot pass G0. Run the existing sample tests separately. Before G3 do not modify application source, IaC or workflows, except explicit accelerator maintenance authorized separately. No cloud write, terraform apply/destroy, Git push, or deployment without separate explicit authorization. Never treat a G6 entry as automatic cloud execution permission.

## Continuity
At every checkpoint update `docs/project/increments/<INC-ID>/status.md` with completed tasks, pending decisions, exact artifact paths, blockers and next action. Review changes and approvals when resuming a session. Persist approved sanitized artifacts through an agreed Git process; keep restricted inputs and output local. See `human-approval-policy.md`, `traceability-model.md` and `artifact-catalog.md`.

For a clean clone, initialize missing empty workpack files first with `python -m scripts.init_agentic --project docs/project/increments/<INC-ID>`; this preserves existing files. For G6, prepare `docs/project/increments/<INC-ID>/release-readiness.md` using release and rollback evidence.

## v0.3 extension: Code First, Spec Driven, Notebook Assisted
G0 is unchanged. At G1 group FR/BR into draft UC records using create-use-case before human business review. G1 approvals require UC coverage for new workpacks. At G2 profile authorized data when available, optionally create exploration notebooks, refine DS/MAP/PL and link UC to planned independent tests; stop for design approval. At G3 link approved UC to ready US and TC. At G4 implement pure PySpark and/or reviewed static Spark SQL from the mapping, validate it independently, then integrate with the approved runtime. G5 review reconciliation, quality and security; optimize Spark only if justified by evidence, then rerun regression. G6 remains release readiness, not authorization to self-deploy. See `transformation-engineering-guide.md` and the updated delivery guide. Declarative workflow files remain procedures, not an orchestration engine. Notebook and optimization skills are conditional, not mandatory for all datasets.

## v0.5 — initialize before discovery
Initialize from the neutral factory with explicit cloud/platform selection. `config/project-profile.yaml` records the candidate selection and `PROJECT.md` identifies the project. Customer project contains only the selected profile. G0/G1 collect requirements; G2 records human-approved profile, runtime, storage, resource ownership and decision reference in an ADR. `python -m scripts.profile validate` checks structure, `python -m scripts.profile skills --gate G4` selects candidates. Reference profiles have code/infra, starters have local engineering source and draft provider plans. Complete the missing platform work under approved stories. G5/G6 must include actual active-profile runtime, security and deployment evidence. No autonomous approval or deployment.

## RC9.2 — Observability with Claude
Pide: «Utiliza Observability Engineer para revisar los requisitos confirmados, diseñar la solución de logging y preparar las actividades de la fase actual. No apruebes ni despliegues». Sigue `docs/agentic/observability-guide.md` (ruta desde la raíz). Los siete procedimientos son capacidades de diseño/ingeniería, no servicios cloud desplegados. Aplica gates y operaciones humanas existentes; evidencia autorizada únicamente.
