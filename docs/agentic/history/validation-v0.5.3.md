# v0.5.3 — Execution & Evidence Certification: validation

## Scope and actual runtime
Built from the supplied v0.5.2 full ZIP (416 files), not the live remote or a customer checkout. Linux Python 3.13.5, OpenJDK 21, pytest/PyYAML/nbformat available; Python 3.11, Java 17, PySpark, PyArrow, Terraform and Claude Code CLI unavailable. Attempted PyArrow installation in an isolated temporary target; no compatible distribution was available from the configured package source. No deployment, cloud calls, remote pushes, external skills installation or credential use. Supported runtime remains Python 3.11 / Java 17 / PySpark 3.5.4. No production certification.

## Observed local results
| Workspace | Passed | Skipped | Failed |
|---|---:|---:|---:|
| v0.5.3 factory | 173 | 6 | 0 |
| Generated AWS Glue | 123 | 7 | 0 |
| Generated Azure Native | 121 | 6 | 0 |
| Generated Microsoft Fabric | 121 | 6 | 0 |
| Generated Azure Databricks | 121 | 6 | 0 |

Executed `python -m pytest -q -ra` independently in factory and each new exported project. Overlapping suites, not unique test totals. First factory attempt timed out without a final report; the repeated run exited 0 (42.05 seconds). Five common skips require Spark, one new skip requires PyArrow; AWS has one additional Spark-dependent module skip. `REQUIRE_SPARK=1 python -m pytest -q tests/unit/test_advanced_spark.py` actually exited 1 because PySpark is unavailable. This is correct fail-closed behavior, not a passed runtime certification. Four selected exports and factory profile validation passed. Existing packaging regressions were included in the factory suite. All existing transformation Python/SQL and Terraform `.tf` files are byte-identical to the base ZIP. Policy settings check and local preflight hook subprocess passed (four synthetic checks); not native Claude hook dispatch. In the generated AWS project, `python -m scripts.validate_execution run --destination <new-path>` exited 2 with missing-candidate diagnostic and created no output directory.

## New evidence checks actually tested
16 passed, 1 skipped in `tests/unit/test_execution_evidence.py`: independent Python CSV/Decimal/date oracle matches original expected.json (9 input, 3 accepted, 6 rejected, ES EUR 20.00, UY EUR 20.00); exact IDs, per-row amounts/reasons, invalid newer version, duplicate and tie handling, input order independence, same counts/wrong values, missing datasets and summary-only rejection, synthetic receipt mutations (missing attempt, nonzero exit, tampered log/data), Git clean/dirty snapshot, an actual harmless non-Spark subprocess with captured output/log, protected paths. Receipt checks isolate the data reader in one unit test. The actual physical Parquet positive/negative schema and replay test is implemented but skipped due to missing PyArrow. No Parquet dataset was read or produced in this environment. No claim of Spark execution, new candidate code execution, native Claude activity or true end-to-end certification.

## Implementation and limitations
The old summary-only command is now explicitly `check-summary`, diagnostic only. New `scripts.validate_execution` runs the fixed local candidate entrypoint twice in independent output directories, requires a clean reviewed tracked Git snapshot, runtime prerequisites and local AWS profile; records actual child process exits, command, runtime, logs, SHA-256 inventories and timestamps. The independent bounded Parquet reader validates physical schemas; the source oracle and multiset checks compare all five datasets against source-derived exact values, including reject multiplicities and replay. Protected acceptance files, no cloud operation. These are local integrity checks, not signed provenance or proof that an arbitrary candidate used Spark. A party with arbitrary write access could forge data/receipts. Human QA must own the trusted checker and review logs, actual code and runtime/session observations. No automatic gate approval. The Orders transformation is deliberately not supplied: Claude must implement it under G0–G4 on approved synthetic specifications. No new agents, skills, platform or generic data generator. Azure Native, Fabric, Databricks remain starters; AWS remains reference only.

## Remaining certification blockers
- Python 3.11 / Java 17 / PySpark 3.5.4 strict Spark and notebook execution in supported environment, PyArrow test and actual two-run candidate datasets; install Terraform and perform offline validate (provider initialization requires network/cache). No cloud plan/apply here.
- Native Claude Code execution and Windows hook dispatch with actual observed evidence; run the G0–G6 exercise with human approvals, independent QA and context metrics. CI configuration exists but no remote run was performed.
- v0.6 Databricks implementation remains future work; no Delta reader or Databricks skills installation claimed. See assistant-runtime-validation.md section D for the exact local execution contract and commands.
