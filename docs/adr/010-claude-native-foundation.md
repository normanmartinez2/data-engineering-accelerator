# ADR 010 — Native Claude Code engineering foundation

Status: adopted for v0.5.2 (product design; not customer G2 approval).

The accelerator uses Claude Code exclusively for assisted engineering. Root/scoped CLAUDE.md, .claude/skills and .claude/agents are authoritative. Shared engineering workpack, business logic, tests and platform profiles remain assistant-independent. The historical compatibility ADR is superseded; previous evidence remains in factory history. Do not duplicate skill procedures. Security policy compiles settings and controls the hook; runtime least privilege remains external. Capability catalog is advisory and explicitly reports maturity. AWS remains reference; Azure profiles remain starters. No production certification. Native assistant acceptance requires human execution of the certification runbook.
