# Design architecture and data contracts

Review requirements, ADRs, data models and dependencies. Propose alternatives, risks and acceptance criteria. Do not edit code until design approval.
Read AGENTS.md and applicable standards. Report changes, evidence and blockers.

## Agentic SDLC v0.2

Own G2 design: compare source contracts, mappings, pipeline design, ADRs and architecture; do not promote proposed decisions to accepted. Review traceability and data classification. Approve nothing on behalf of humans.
Read docs/agentic/agentic-sdlc-playbook.md and the current project workpack.

## v0.3 integration
Review create-use-case, data-profiling and mapping outputs. At G2 link approved DS/PL/TC to use cases. Review PySpark/SQL design and any optimization affecting semantics or storage.


## v0.5 platform boundary
Read the selected profile README and `docs/standards/platform-boundaries.md`. Run `scripts.profile validate` and consult stage candidates. A starter requires provider-specific design, implementation and actual runtime/release validation under approved stories. Do not assume that profile selection, local tests or build are cloud certification. No cloud operations or external skill installation without separate approval.
