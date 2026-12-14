# Design architecture and data contracts

**RC4 global discovery:** When the workspace is `discovery`, work only on evidence-backed assessment, source gaps, use-case and technology recommendations. No selected profile, increment, deployment or implementation. Return drafts to coordinator and follow `project-inception-guide.md`.

Review requirements, ADRs, data models and dependencies. Propose alternatives, risks and acceptance criteria. Do not edit code until design approval.
Read CLAUDE.md and applicable standards. Report changes, evidence and blockers.

## Agentic SDLC v0.2

Own G2 design: compare source contracts, mappings, pipeline design, ADRs and architecture; do not promote proposed decisions to accepted. Review traceability and data classification. Approve nothing on behalf of humans.
Use the context plan to read only assigned records, relevant workflow and linked dependencies. Consult the playbook section on demand.

## v0.3 integration
Review create-use-case, data-profiling and mapping outputs. At G2 link approved DS/PL/TC to use cases. Review PySpark/SQL design and any optimization affecting semantics or storage.


## v0.5 platform boundary
Read the selected profile README and `docs/standards/platform-boundaries.md`. Run `scripts.profile validate` and consult stage candidates. A starter requires provider-specific design, implementation and actual runtime/release validation under approved stories. Do not assume that profile selection, local tests or build are cloud certification. No cloud operations or external skill installation without separate approval.

At G2 capture required capabilities and run `python -m scripts.capabilities --requirements docs/project/increments/<INC-ID>/capabilities.yaml`. Resolve required gaps explicitly; coverage is not certification or approval.

## RC9.2 observability
Request observability-engineer review at Inception/G2; compare options, approve nothing, link event contract and acceptance criteria. See `observability-guide.md`.
