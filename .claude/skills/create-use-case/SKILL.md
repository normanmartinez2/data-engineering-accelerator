---
name: create-use-case
description: Convert scoped requirements into traceable Data Engineering use cases with acceptance and dependencies.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# create-use-case

**RC4 global discovery:** In `workspace: discovery`, propose prioritized UC records in `docs/project/foundation/inception.yaml` using source references and objectives. No approved FR/BR or G0 required for a global candidate. Do not create a workpack. After activation refine the same UC IDs in the selected increment; use the steps below.

**Role / stage:**
- Responsible: `business-analyst`.
- Supporting/review: data-architect, data-engineer, delivery-planner, qa-engineer.
- Stage: G1 (draft after G0; before G1 approval); G2 links design.

**Inputs:** Authorized DOC references; draft or reviewed FR/NFR and BR; scope, consumers, gaps, and architecture constraints.

G0 approved for scope. Do not assert requirements are approved until the business owner records a real decision.

## Execute
1. Group FR/NFR and BR into measurable business outcomes. Describe owner, consumer, trigger, source and expected output, exclusions, business value and alternative paths. Distinguish discovery findings from proposals.
2. Create stable UC IDs in docs/project/increments/<INC-ID>/use-cases.yaml using the canonical schema; keep draft. At G1 DS/PL refs may be empty; add them when actual design records exist at G2. Use IDs of source documents through the FR/BR source locators, not fake source-system IDs.
3. Record gaps for absent owners, semantics, volumes and acceptance. Identify dependencies between use cases and candidate vertical slices. Link each requirement to at least one scoped case; avoid artificial one-to-one mappings.
4. Use independent Architect/QA review of grain, acceptance and coverage. Ask Business Owner for explicit approval; only a human records approved_by/approved_at and approved status.
5. At G2 link actual approved datasets/pipelines and planned tests; at G3 link ready stories and acceptance tests. Run validator at the relevant gate; stop and report blockers.

**Outputs / checks:** docs/project/increments/<INC-ID>/use-cases.yaml; optional use-cases.md (narrative); updates to gaps and links in requirements/rules, datasets, pipelines, test-cases and stories when applicable.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence). [Practical reference](references/practice.md).
