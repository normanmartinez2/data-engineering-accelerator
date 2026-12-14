# Traceability model

## RC9.1 — Trabajar conversando con Claude

El flujo principal es lenguaje natural. Abre la misma raíz de la instancia y explica tu objetivo; Claude consulta el estado, elige agentes/skills y ejecuta los scripts permitidos mediante el runner del proyecto. Los bloques CLI son referencias técnicas, salvo los pasos señalados como humanos (aprobación, activación, sincronización, registro, actualización, publicación y DEV autorizado). No los memorices ni los ejecutes rutinariamente. Consulta [Conversational Playbook](conversational-playbook.md). Si el guard bloquea una acción, no lo eludas.

**Ejemplo de prompt:** «Comprueba trazabilidad entre los requisitos, historias y pruebas de este incremento».

Register documents by DOC ID and section locator. Requirements use FR/NFR, business rules BR, datasets DS, mapping MAP, pipeline PL, story US, test TC, evidence EV. Never recycle IDs. `artifact-catalog.md` defines relationships. Tests link requirements/rules, stories link tests, evidence links story and test. Record commit/PR/run IDs in evidence where applicable. When a rule changes, find dependent mappings, stories, tests and pipelines; invalidate affected approvals. Report missing references before implementation. Use `scripts.validate_agentic` for basic graph and gate checks; review semantic coverage manually.

## v0.3 use case trace
DOC/locator → FR/NFR and BR → UC → DS/MAP/PL → US → TC → code/SQL/commit → EV → human gate. UC and requirement/rule relationships are many-to-many; do not assume one UC per pipeline. A G2 case must reference approved designs and planned tests; G3 requires ready stories covering approved requirements; G4 requires planned UC tests covered by stories and the original evidence checks. Store optional reciprocal use_case_refs consistently. Structural checks are not a semantic or authorization guarantee.

## v0.4
Add the active profile ID, runtime/format and approved architecture decision to the design, story scope, release readiness and validation evidence where applicable. Profile configuration does not replace DOC/FR/BR/UC/DS/MAP/PL/US/TC/EV references. Changing technology can invalidate prior design, implementation and release approvals; reopen affected gates with human agreement.
