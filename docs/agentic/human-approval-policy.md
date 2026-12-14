> **RC3 precedence:** gates are increment-scoped. G2 allows separately authorized operator spikes after G0/G1; G3 defines a human-reviewed validation plan and DEV enablement; G4 iterates story → unit tests → authorized DEV → independent QA, then integration/use-case checks. G5 includes UAT if required; G6 is release readiness. Follow `incremental-dev-guide.md` for exact execution/approval contracts. Legacy examples illustrate schemas only.

## RC9.1 — Trabajar conversando con Claude

El flujo principal es lenguaje natural. Abre la misma raíz de la instancia y explica tu objetivo; Claude consulta el estado, elige agentes/skills y ejecuta los scripts permitidos mediante el runner del proyecto. Los bloques CLI son referencias técnicas, salvo los pasos señalados como humanos (aprobación, activación, sincronización, registro, actualización, publicación y DEV autorizado). No los memorices ni los ejecutes rutinariamente. Consulta [Conversational Playbook](conversational-playbook.md). Si el guard bloquea una acción, no lo eludas.

**Ejemplo de prompt:** «Prepara el paquete de revisión y dime qué debe validar y registrar el responsable humano».


# Human approval policy
Only an authorized human approves a gate, never an agent. The human records gate ID, decision, identity, ISO date, evidence locator and exact increment scope in `docs/project/increments/<INC-ID>/gates.yaml`. Approval changes must be auditable; keep prior decisions in approved project history or local archive. Material changes to scope, contracts or architecture invalidate affected and downstream decisions: remove/replace current records after human review. A rejected gate blocks progression. Do not infer approval from silence or a successful script. Gate approvals are not security controls; use IAM, protected environments and PR review. G6 does not grant credentials or permission to execute a deployment; separately authorize the operation.

RC6 knowledge: candidate registration never grants an approval. Human record/change review, bounded document sync, and acknowledgement of manual revalidation are distinct actions. Pending approved/applied changes block affected increment readiness until revalidation is acknowledged; original gate/evidence/grant files remain untouched. Local reviewer strings/hashes are not authenticated attestations.
