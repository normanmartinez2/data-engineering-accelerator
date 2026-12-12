> **RC3 precedence:** gates are increment-scoped. G2 allows separately authorized operator spikes after G0/G1; G3 defines a human-reviewed validation plan and DEV enablement; G4 iterates story → unit tests → authorized DEV → independent QA, then integration/use-case checks. G5 includes UAT if required; G6 is release readiness. Follow `incremental-dev-guide.md` for exact execution/approval contracts. Legacy examples illustrate schemas only.

# Agentic SDLC
Requirement → architect design → human approval → data/infra implementation (disjoint files) → QA and security review → consolidated PR → human review and CI → authorized deployment. Capture issue/ADR references and measured tests, not merely generated artifacts. Claude Code coordinates engineering and native subagents may perform independent review. No remote or AWS changes by an assistant without approval.

## v0.2
This original summary is superseded for new project initiation by `agentic-sdlc-playbook.md`, `quality-gates.md` and `workflows/`. The demo development flow remains valid for authorized accelerator maintenance.
