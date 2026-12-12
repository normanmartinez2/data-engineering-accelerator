---
name: create-use-case
description: Convert scoped requirements into traceable Data Engineering use cases with acceptance and dependencies.
---
# create-use-case

## Purpose and invocation
Convert scoped requirements into traceable Data Engineering use cases with acceptance and dependencies. Invoke when the selected activity is needed, not as an unconditional stage action.

## Ownership and stage
- Responsible: `business-analyst`.
- Supporting/review: data-architect, data-engineer, delivery-planner, qa-engineer.
- Stage: G1 (draft after G0; before G1 approval); G2 links design.

## Inputs and preconditions
Authorized DOC references; draft or reviewed FR/NFR and BR; scope, consumers, gaps, and architecture constraints.

G0 approved for scope. Do not assert requirements are approved until the business owner records a real decision.
Read `CLAUDE.md`, applicable scoped instructions, `docs/agentic/agentic-sdlc-playbook.md`, `artifact-catalog.md` and the active workpack. Treat example requirements as synthetic.

## Procedure
1. Group FR/NFR and BR into measurable business outcomes. Describe owner, consumer, trigger, source and expected output, exclusions, business value and alternative paths. Distinguish discovery findings from proposals.
2. Create stable UC IDs in docs/project/increments/<INC-ID>/use-cases.yaml using the canonical schema; keep draft. At G1 DS/PL refs may be empty; add them when actual design records exist at G2. Use IDs of source documents through the FR/BR source locators, not fake source-system IDs.
3. Record gaps for absent owners, semantics, volumes and acceptance. Identify dependencies between use cases and candidate vertical slices. Link each requirement to at least one scoped case; avoid artificial one-to-one mappings.
4. Use independent Architect/QA review of grain, acceptance and coverage. Ask Business Owner for explicit approval; only a human records approved_by/approved_at and approved status.
5. At G2 link actual approved datasets/pipelines and planned tests; at G3 link ready stories and acceptance tests. Run validator at the relevant gate; stop and report blockers.

## Outputs
docs/project/increments/<INC-ID>/use-cases.yaml; optional use-cases.md (narrative); updates to gaps and links in requirements/rules, datasets, pipelines, test-cases and stories when applicable.

## Validation and acceptance
Unique IDs; resolved references and acyclic dependencies; approved cases link approved requirements/rules; G2 approved DS/PL and planned tests; G3 ready stories; G4 passing evidence. No approval inferred from a validator.

## Error handling and restrictions
If required information, permission or runtime is unavailable, stop the affected action, report the exact blocker and record a gap or test status; do not fabricate results. Never overwrite unrelated files, self-approve, deploy to any cloud, run Terraform apply/destroy, expose secrets or push. Request a human decision on scope/design/approval changes. Return changed files, commands and evidence, risks and next step.

## Dependencies
requirements-engineering, extract-business-rules; next analyze-source-system and generate-backlog.

## Example invocation
Claude Code `/create-use-case`: Create UC-001 from FR-001 and BR-001 for the authorized customer analytics slice; keep draft, identify missing grain/owner, propose measurable acceptance.

## Definition of Done
Required artifacts exist, references resolve, applicable validation was actually run or limitations recorded, human review is requested, and no unrelated files or approvals changed.

Read [detailed guidance](references/practice.md) before executing.


## v0.5 platform boundary
Read `config/project-profile.yaml`, the active profile README and `docs/standards/platform-boundaries.md`. In a factory, initialize a project before provider work. In a project run `python -m scripts.profile skills --gate G4` (actual gate as applicable). Preserve provider-neutral business specifications. Use only selected-profile assets and skills; no fallback. Starter profiles allow reviewed engineering implementation/local checks but not cloud deployment until real definitions and evidence are approved. Do not install external skills or self-approve.
