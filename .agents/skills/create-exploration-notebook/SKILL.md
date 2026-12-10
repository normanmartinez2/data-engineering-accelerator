---
name: create-exploration-notebook
description: Create VS Code Jupyter notebooks for profiling, prototyping and validation using shared transformation code.
---
# create-exploration-notebook

## Purpose and invocation
Create VS Code Jupyter notebooks for profiling, prototyping and validation using shared transformation code. Invoke when the selected activity is needed, not as an unconditional stage action.

## Ownership and stage
- Responsible: `data-engineer`.
- Supporting/review: data-architect, qa-engineer.
- Stage: G2 optional; G4/G5 optional verification.

## Inputs and preconditions
Use case, authorized sample, DS and mapping drafts or approved design, local Python 3.11 and Spark runtime.

G2 design may use temporary synthetic experiments; production source changes require approved G3 and authorized story. No cloud sessions without separate approval.
Read `AGENTS.md`, applicable scoped instructions, `docs/agentic/agentic-sdlc-playbook.md`, `artifact-catalog.md` and the active workpack. Treat example requirements as synthetic.

## Procedure
1. Select a purpose: discovery, profiling, experiment, validation or performance. Read local environment instructions and data classification. Copy/instantiate template at a new path; never overwrite existing notebooks.
2. Include context/UC, source version, parameterized local path, Spark initialization (UTC), schema inspection, aggregate profiling, null and duplicate analysis, questions, conclusions. Use bounded aggregates; never display production records.
3. For validation import reusable project functions and bundled SQL; do not duplicate production transformations inside notebooks. Use approved expected values and compare actual clean/rejected/Gold results.
4. Save valid nbformat 4 without embedded output; structurally validate with nbformat and execute synthetic notebook via a local selected kernel when available. Stop Spark after execution. Record actual pass/failure and dependency blockers.
5. Keep exploratory decisions separate from approved requirements; propose changed contracts/rules through gates.

## Outputs
notebooks/<purpose>/<dataset>.ipynb, local execution evidence under logs/ or approved evidence store; findings under docs/project.

## Validation and acceptance
Valid notebook format; correct kernel, configurable paths, no credentials or embedded PII; no production logic duplication; independent expected outcomes; real execution reported separately.

## Error handling and restrictions
If required information, permission or runtime is unavailable, stop the affected action, report the exact blocker and record a gap or test status; do not fabricate results. Never overwrite unrelated files, self-approve, deploy to any cloud, run Terraform apply/destroy, expose secrets or push. Request a human decision on scope/design/approval changes. Return changed files, commands and evidence, risks and next step.

## Dependencies
data-profiling; create-pyspark-transformation/create-sql-transformation if approved; validate-transformation.

## Example invocation
Codex `$create-exploration-notebook` / Claude Code `/create-exploration-notebook`: Generate a fresh synthetic UC-001 notebook using python -m scripts.build_notebooks --output notebooks/examples/my_demo.ipynb and execute the shipped demo using scripts.execute_notebook.

## Definition of Done
Required artifacts exist, references resolve, applicable validation was actually run or limitations recorded, human review is requested, and no unrelated files or approvals changed.

Read [detailed guidance](references/practice.md) before executing.


## v0.5 platform boundary
Read `config/project-profile.yaml`, the active profile README and `docs/standards/platform-boundaries.md`. In a factory, initialize a project before provider work. In a project run `python -m scripts.profile skills --gate G4` (actual gate as applicable). Preserve provider-neutral business specifications. Use only selected-profile assets and skills; no fallback. Starter profiles allow reviewed engineering implementation/local checks but not cloud deployment until real definitions and evidence are approved. Do not install external skills or self-approve.
