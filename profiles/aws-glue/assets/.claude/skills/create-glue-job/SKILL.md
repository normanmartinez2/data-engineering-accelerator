---
name: create-glue-job
description: Create or update a Glue PySpark job for the aws-glue profile only.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# Create or update a Glue PySpark job

**Role / stage:** data-engineer · G4 · aws-glue

**Inputs:** Approved job spec, DS/MAP/US, runtime/IAM decisions.

## Execute
1. Keep shared transformation imports in Glue wrapper; parameterize stage/source/target/quarantine, explicit schema and log counts. Match artifact script_location and extra Python files to Terraform ownership.
2. Validate local Spark, package and inspect manifest; verify Glue arguments, dependency, role and DEV run only with separate authorization.

**Outputs / checks:** Glue source and tests, metadata and build; no deployment.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence).
