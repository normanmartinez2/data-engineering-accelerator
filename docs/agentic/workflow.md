> **RC3 precedence:** gates are increment-scoped. G2 allows separately authorized operator spikes after G0/G1; G3 defines a human-reviewed validation plan and DEV enablement; G4 iterates story → unit tests → authorized DEV → independent QA, then integration/use-case checks. G5 includes UAT if required; G6 is release readiness. Follow `incremental-dev-guide.md` for exact execution/approval contracts. Legacy examples illustrate schemas only.

## RC9.1 — Trabajar conversando con Claude

El flujo principal es lenguaje natural. Abre la misma raíz de la instancia y explica tu objetivo; Claude consulta el estado, elige agentes/skills y ejecuta los scripts permitidos mediante el runner del proyecto. Los bloques CLI son referencias técnicas, salvo los pasos señalados como humanos (aprobación, activación, sincronización, registro, actualización, publicación y DEV autorizado). No los memorices ni los ejecutes rutinariamente. Consulta [Conversational Playbook](conversational-playbook.md). Si el guard bloquea una acción, no lo eludas.

**Ejemplo de prompt:** «Retoma el incremento actual y propón el siguiente paso permitido por el Gate».


> **RC9 instance mode:** client paths and project CLI examples below are relative to the internal project. Keep the outer Code workspace open; use `python -m scripts.instance run scripts.<module> ...` from Claude (tests: `python -m scripts.instance run pytest ...`). Human-only actions, setup and Git use an independent human terminal; no Git required to bootstrap. External generation and release verification examples are legacy/synthetic standalone routes, not the RC9 default. See [Self-Contained Instance Guide](self-contained-instance-guide.md).

# Agentic SDLC
Requirement → architect design → human approval → data/infra implementation (disjoint files) → QA and security review → consolidated PR → human review and CI → authorized deployment. Capture issue/ADR references and measured tests, not merely generated artifacts. Claude Code coordinates engineering and native subagents may perform independent review. No remote or AWS changes by an assistant without approval.

## v0.2
This original summary is superseded for new project initiation by `agentic-sdlc-playbook.md`, `quality-gates.md` and `workflows/`. The demo development flow remains valid for authorized accelerator maintenance.
