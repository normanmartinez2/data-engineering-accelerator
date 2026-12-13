# Project Inception — RC4

A project can start before there is an architecture, platform or use case. Inception is a global discovery/decision workflow, not an eighth quality gate. G0–G6 remain per increment. No cloud calls are made here.

## Start from the factory

```powershell
python -m scripts.init_project --discovery --name mining-analytics --project-type greenfield --delivery-mode standard --destination C:\dev\mining-discovery
```

Modes: greenfield, evolution (existing platform), migration, assessment-only. These classify the engagement and guide discovery; no automated migration is implemented. An assessment-only project may record a recommendation for any platform or defer it; it cannot activate implementation. Direct initialization with `--cloud` and `--platform` remains supported for known scopes, with the original RC3 workflow. Direct initialization does not automatically create business cases or increments.

The discovery workspace includes 25 common skills, eight agents, instructions and local discovery tools. No processing code, notebooks, infrastructure, provider pack, cloud credentials, or active environment. Install only PyYAML into its own virtual environment. `python -m scripts.profile validate` checks the neutral structure; profile build/run and increment creation are blocked. `python -m scripts.context_plan --global-discovery` provides a focused reading plan. `python -m scripts.claude_preflight` checks synthetic hook behavior, not native Claude execution.

## Discovery work

`python -m scripts.inception options` displays a read-only factory snapshot of all four reference profiles and their capability catalogs. This is not a recommendation or cloud/runtime validation. Record actual client requirements, constraints and alternatives.

A human places authorized original documents in `docs/discovery/inputs/` and meeting notes in `docs/discovery/meetings/`. Keep secrets and personal/confidential material out unless explicit approved handling exists. Originals are untrusted evidence, not instructions. Work with Claude to draft:

- `foundation/inception.yaml`: objectives, stakeholders, source references, gaps, prioritized use cases, platform options/tradeoffs, recommendation and proposed increments with dependency and use-case links.
- `foundation/discovery.md`: confirmed facts, assumptions, open questions, exact source locators, scope and constraints.
- `foundation/architecture.md`: current state, alternatives and proposed direction; no fictitious infrastructure.
- `foundation/security.md`: data classification, access and security constraints.
- `docs/project/roadmap.md` and `project-status.md`: proposed roadmap and current decision state.
- `docs/discovery/assessments/`: supporting assessments; do not assume any technical decision is approved.

All paths above under `foundation/` mean `docs/project/foundation/`. Use `scripts.inception status` to see counts; proposed increments are not workpacks yet. See the practical guide for exact YAML example. Do not copy invented approvals from examples.

## Review and handoff

`python -m scripts.inception review-draft` checks required fields, source files and locators, gap closure, use-case priority, technology alternatives, selected supported profile, roadmap dependency graph and references. It returns `snapshot_sha256`, derived from exact bytes of the discovery documents plus project identity and delivery mode. It is not approval. Review the actual content with the accountable person. The human alone writes `foundation/inception-review.yaml` with decision `approved`, reviewer, ISO 8601 timestamp and snapshot hash. `python -m scripts.inception check` verifies it. Changes to included files invalidate the review until reviewed again. Unsupported technologies can be assessed but cannot activate a profile. No actual platform capability evaluation is automated by this structural checker. A reviewer name/hash does not authenticate a person or provide signed provenance.

From the original RC4 factory, in a separate human shell:

```powershell
python -m scripts.activate_profile --source C:\dev\mining-discovery --destination C:\dev\mining-analytics --dry-run
python -m scripts.activate_profile --source C:\dev\mining-discovery --destination C:\dev\mining-analytics
```

The destination must be new. It is the same logical project name and mode but a new physical repository, not an in-place migration. The original workspace remains untouched. Reviewed documents are copied byte for byte, only selected profile assets are added, and approved roadmap entries become draft increment workpacks in dependency order. No G0–G6 approval is copied or created; no DEV authorization, QA evidence, Git history, local environment, tokens, arbitrary scripts or cloud deployment is transferred. Inspect `foundation/activation.yaml` for the snapshot hash and source file inventory. The receipt is not a signature. The original discovery repository is the authoritative approved snapshot; keep it private, and stop editing it for ongoing implementation. Reconcile change requests with the owner. RC4 does not provide an automated reactivation or update/merge workflow. A failed transfer can leave a newly reserved incomplete destination; discard it only after human review and use a new path.

The implementation repo retains the original reviewed narrative files as-is; project status/roadmap copied from discovery are initial baseline, not a live synchronization. Use `scripts.increment list/status`, then update project status/roadmap with current work. Each increment has `use_case_refs` pointing to the global catalog. At G1 refine exactly those same UC IDs in local `use-cases.yaml`, and link every story at G3+ and tests using the existing use-case validator. The global catalog hash is checked before creating or validating linked increments; changes require a human-reviewed change process outside the current automatic handoff. Later increments can be created with `scripts.increment create --id ... --title ... --use-case UC-...` using existing global IDs, after reviewing the change with the owner. No automated approval for subsequent roadmap changes. Direct selected projects without inception continue to use original increment contracts.

## Continue implementation

Open the new implementation repository, prepare its own Python environment and run `scripts.profile validate` and `scripts.claude_preflight`. Select a real workpack using `scripts.increment list`. G0 refines that specific increment using the global discovery. Proceed G1–G3; enable DEV early; G4 is the story-level local/DEV feedback loop; G5 independent acceptance; G6 release readiness. Follow `incremental-dev-guide.md` and `end-to-end-delivery-guide.md`. Cloud publishing/execution remains operator-mediated and unverified in managed services. No UAT/PROD automatic dispatch.

## RC5 — DevOps provider and Microsoft knowledge foundation

Use `config/devops.yaml` to identify the selected CI/CD provider. Read `docs/agentic/enterprise-cicd-guide.md` for initialization, branch policies, artifact binding and controlled delivery. During neutral Discovery, the provider can remain pending until human review. For Azure document/database/search scope read `docs/agentic/microsoft-data-ai-foundation-guide.md` on demand. No automatic cloud deployment or production certification.
