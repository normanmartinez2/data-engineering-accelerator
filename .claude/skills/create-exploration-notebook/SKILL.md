---
name: create-exploration-notebook
description: Create VS Code Jupyter notebooks for profiling, prototyping and validation using shared transformation code.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# create-exploration-notebook

**Role / stage:**
- Responsible: `data-engineer`.
- Supporting/review: data-architect, qa-engineer.
- Stage: G2 optional; G4/G5 optional verification.

**Inputs:** Use case, authorized sample, DS and mapping drafts or approved design, local Python 3.11 and Spark runtime.

G2 design may use temporary synthetic experiments; production source changes require approved G3 and authorized story. No cloud sessions without separate approval.

## Execute
1. Select a purpose: discovery, profiling, experiment, validation or performance. Read local environment instructions and data classification. Copy/instantiate template at a new path; never overwrite existing notebooks.
2. Include context/UC, source version, parameterized local path, Spark initialization (UTC), schema inspection, aggregate profiling, null and duplicate analysis, questions, conclusions. Use bounded aggregates; never display production records.
3. For validation import reusable project functions and bundled SQL; do not duplicate production transformations inside notebooks. Use approved expected values and compare actual clean/rejected/Gold results.
4. Save valid nbformat 4 without embedded output; structurally validate with nbformat and execute synthetic notebook via a local selected kernel when available. Stop Spark after execution. Record actual pass/failure and dependency blockers.
5. Keep exploratory decisions separate from approved requirements; propose changed contracts/rules through gates.

**Outputs / checks:** notebooks/<purpose>/<dataset>.ipynb, local execution evidence under logs/ or approved evidence store; findings under docs/project/increments/<INC-ID>.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence). [Practical reference](references/practice.md).
