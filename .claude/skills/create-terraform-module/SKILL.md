---
name: create-terraform-module
description: Create reusable Terraform module. Use for matching repository tasks.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# Create reusable Terraform module

**Role / stage:** cloud-infrastructure · G4

**Inputs:** Approved architecture, provider constraints, resource ownership, authorized paths.

## Execute
1. Define provider/version, module inputs/outputs, environment state isolation, encryption, network access and least privilege. Avoid duplicate ownership with application deployment.
2. Run fmt/check and offline init/validate only as authorized; plan with approved identity/environment separately. Do not edit protected IAM/PROD through an agent.

**Outputs / checks:** Module and tests; actual validation and plan evidence if authorized; no apply.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence).

For a Microsoft knowledge workload, read `docs/agentic/microsoft-data-ai-foundation-guide.md` and the optional knowledge-foundation Terraform root when present. Do not deploy from Claude Code.
