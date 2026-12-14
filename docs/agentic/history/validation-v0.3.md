# Validation v0.3.0 — reconstruction

## Scope and provenance
- Reconstructed from the uploaded `aws-datalake-accelerator-v0.2-full(1).zip` (229 original files) and `Guia_AWS_Data_Lake_Accelerator_v0.2(1).md`. The Claude-generated v0.3 source was not available; this is a fresh implementation of the agreed enhancement, not recovery of that exact source or its reported tests.
- The original customer transformations, runtime pipeline, Glue entrypoint, Lambda handler, metadata, Terraform and technical pipeline manifest remain byte-for-byte unchanged. No original file path is removed. The original v0.2 validation report and original uploaded delivery guide are intact. Existing workflow/docs/skills changed only to integrate new functionality and safety controls. Built artifacts were regenerated deliberately.
- 27 canonical skills, 27 Claude adapters, 8 Codex agents, 8 Claude agents; both assistants share canonical role instructions.
- The single ZIP has one repository root; no update payloads, upgrade scripts or separate versioned development tree. All historical docs remain inside the documentation tree. Git is not initialized in the ZIP: initialize only after inspecting the clean extraction and staged set. No history invented.

## Executed locally (container)
| Check | Result |
|---|---|
| `python -m pytest -q -ra` | 51 passed, 6 skipped, 0 failed. Original 10 unit tests preserved. Five new Spark tests and the original Spark end-to-end test skipped because PySpark is absent. |
| `REQUIRE_SPARK=1 python -m pytest -q -ra` | Expected nonzero exit (1), explicit PySpark-unavailable message. Confirms the strict missing-dependency gate, not a Spark test pass. |
| `python -m scripts.validate_metadata` | Passed |
| `python -m scripts.validate_agentic --project docs/project` | Passed (empty workpack structure only) |
| Same with `--gate G0` | Expected nonzero: no authorized source and no discovery narrative |
| `python -m scripts.validate_agentic --project docs/agentic/examples/synthetic-workpack` | Passed; legacy v0.2 warning |
| `python -m scripts.validate_agentic --project docs/agentic/examples/synthetic-uc001` | Passed; draft only |
| Same with `--gate G1` | Expected nonzero: no G0 approval, no approved FR/BR/UC and missing summary |
| `python -m scripts.build_sql_bundle --check` | Passed |
| `python -m scripts.build_artifacts` | Passed; regenerated manifest and zip, original job/validator artifact bytes preserved |
| Packaging unit tests | Passed: deterministic rebuild, SQL source change regenerates bundle, zip-only imports for SQL module |
| Local CSV/JSON/JSONL profiling, reconciliation and benchmark unit tests | Passed; synthetic profile generated from original sample |
| Notebook structural validation, Python syntax in cells | Passed; execution in kernel not attempted |
| Python AST, YAML, JSON, TOML parsing | Passed; not runtime validation of assistant configurations or Terraform |
| Canonical skills, adapter references, agents, workflow references and baseline paths | Passed |
| Baseline comparison and guide SHA-256 | All 229 paths present; original guide byte-identical; see reconstruction-inventory.json |

## Environment and unexecuted checks
Container Python 3.13.5, OpenJDK 21, no Python 3.11, Java 17, PySpark, pyarrow or Terraform CLI. Pure-Python tests ran in this environment, **not** the Glue 5.0 target runtime. No actual Spark transformations, SQL execution, Spark profiling, notebook execution, Glue runtime, Terraform validate/plan/apply, CI remote run, Windows PowerShell, Docker, assistant skill discovery or AWS deployment was verified. Parquet profiling dependency and execution are unverified. No measurements of Spark performance. There is no claim of production readiness. CI is configured to run Python 3.11/Java 17/PySpark 3.5.4, require Spark, execute the synthetic notebook and validate Terraform. That workflow must still actually run. No credentials were used, no resources created, no Git commits/push/tags/remotes.

## Design decisions and remaining risks
- Canonical `use-cases.yaml` is optional for historical packs, mandatory from G1 if present in new/migrated packs. Structural checks validate recorded fields but cannot authenticate human sign-off or prove semantic adequacy. G0–G6 remain unchanged. The empty project contains no approved data or test evidence.
- Profile reports are bounded and aggregate-only by default; local JSON arrays capped, Parquet optional, Spark approximate cardinality. Aggregate disclosure still needs client approval. Numeric summaries require explicit opt-in for authorized nonsensitive data. Do not equate inferred data family with contract or approved rule.
- UC-001 deliberately reuses original Silver semantics. Static SQL Gold is a separate local example and is included in the Glue zip, but the original AWS job still uses original PySpark Gold. Wiring a new SQL Glue pipeline requires an explicitly authorized story and runtime test. No second Glue job/workflow is deployed or provisioned.
- CI/release require Spark and local checks; production apply is blocked in workflow until exact post-plan approval, immutable promotion and production controls exist. DEV/UAT apply policy still needs independent governance and exact-plan review. The previous limitations on snapshot atomicity, generic multi-pipeline generation, monitoring, real ingestion, Terraform and deployment remain.
- No autonomous SDLC execution engine. No new AWS services, no arbitrary cleanup or deletion of project assets.

## Next validation on Windows or authorized CI
Run `scripts/setup.ps1` in a new extraction; confirm Python 3.11, Java 17 and PySpark 3.5.4. Set `REQUIRE_SPARK=1`, run the complete pytest suite, `scripts.run_local`, `scripts.run_uc001` and execute the notebook. Run Terraform `init -backend=false`/`validate` in bootstrap and all three environments after build; only authorized provider downloads. Test Claude Code and Codex skill discovery from the root, and review all actual evidence before claiming stabilization. See the delivery guide and transformation guide for full commands.
