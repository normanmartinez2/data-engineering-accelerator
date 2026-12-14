> RC4: Global Discovery precedes any increment when scope/technology is unknown. Its separate human snapshot review is not G0 and does not approve any increment gate. See `project-inception-guide.md`.

## RC9.1 — Trabajar conversando con Claude

El flujo principal es lenguaje natural. Abre la misma raíz de la instancia y explica tu objetivo; Claude consulta el estado, elige agentes/skills y ejecuta los scripts permitidos mediante el runner del proyecto. Los bloques CLI son referencias técnicas, salvo los pasos señalados como humanos (aprobación, activación, sincronización, registro, actualización, publicación y DEV autorizado). No los memorices ni los ejecutes rutinariamente. Consulta [Conversational Playbook](conversational-playbook.md). Si el guard bloquea una acción, no lo eludas.

**Ejemplo de prompt:** «Comprueba si el Gate actual está listo para revisión, sin aprobarlo».


> **RC3 precedence:** gates are increment-scoped. G2 allows separately authorized operator spikes after G0/G1; G3 defines a human-reviewed validation plan and DEV enablement; G4 iterates story → unit tests → authorized DEV → independent QA, then integration/use-case checks. G5 includes UAT if required; G6 is release readiness. Follow `incremental-dev-guide.md` for exact execution/approval contracts. Legacy examples illustrate schemas only.

# Quality gates and readiness

| Gate | Minimum exit evidence | Authorized reviewer |
|---|---|---|
| G0 | Registered authorized sources, assessment, gaps classified and no unresolved blocking gap | Architect / product owner |
| G1 | Approved scoped requirements and applicable business rules, source locators, testable acceptance, no unresolved contradictions | Business owner |
| G2 | Approved source/dataset contracts, mappings and pipeline specifications, security and QA design review, proposed/accepted ADR decisions, tests planned | Data architect with security/QA |
| G3 | Approved vertical slice backlog, test coverage, acyclic dependencies, ready stories and implementation plan | Delivery lead / architect |
| G4 | Code review, actual tests and build results, IaC validation where applicable, no missing evidence | Technical lead |
| G5 | Acceptance and independent security/QA review, reconciliation and operational readiness | Business owner / security / QA |
| G6 | Environment and release evidence, rollback, CI approvals, change ticket and release authorization | Release authority |

The validator is a minimum structural check. It cannot verify signatures, semantic correctness, evidence authenticity, path ownership, confidentiality, security or whether a human actually made a decision. A passing result means ready for review, not approved. Reviewers must check scope, unresolved gaps and evidence independently. For a pipeline with no business rules or field mappings, document the reason and obtain human approval; the initial strict validator assumes a Medallion slice includes both.

## v0.3 additions (no new gates)
For new workpacks, G1 also needs human-approved UC records and approved requirements coverage; G2 adds approved DS/PL references plus planned UC tests covering FR/BR; G3 adds linked ready story coverage; G4 adds planned UC test links to ready stories and actual evidence according to the original checks. Legacy packs lacking use-cases.yaml retain the original schema checks; report missing UC validation. No agent may record approval. Profile/notebook/optimization results are optional except where project requirements make them necessary. Critical runtime skips block readiness. No PROD apply until exact-plan post-review approval and immutable promotion are implemented and verified.

## v0.4 platform evidence
At G2 record the selected profile, exact runtime/format and ADR review; at G3/G4 ensure a supported implementation exists and run `python -m scripts.profile validate`. G4/G5 require real profile-specific tests and G6 requires profile/account/commit/artifact references. These checks complement the existing human gates; the workpack validator does not authenticate profile approval or execute cloud checks.

## RC9.2 — Observability review
For applicable pipelines use `docs/agentic/observability/acceptance-checklist.md`. Trace requirements, ADR/design, stories, tests and independent evidence through existing G0–G6. Missing mandatory coverage must be raised to the human reviewer. This is a review requirement, not a new structural gate checker; approval rules and validators are unchanged.
