# v0.5.1 — Stabilization & Context Engineering: validation evidence

## Scope and environment
Rebuilt from the supplied v0.5 full ZIP (381 files), not a live GitHub checkout. No GitHub writes, cloud calls, external skills installation or deployment. Local Linux, Python 3.13.5, OpenJDK 21, nbformat installed; PySpark, Python 3.11, Java 17, Terraform and native Codex/Claude executables unavailable. Application runtime support remains Python 3.11/Java 17/PySpark 3.5.4. No production certification.

## Executed tests
| Workspace | Passed | Skipped | Failed |
|---|---:|---:|---:|
| v0.5 baseline factory | 94 | 5 | 0 |
| v0.5.1 factory | 144 | 5 | 0 |
| Generated AWS Glue | 97 | 6 | 0 |
| Generated Azure Native | 95 | 5 | 0 |
| Generated Microsoft Fabric | 95 | 5 | 0 |
| Generated Azure Databricks | 95 | 5 | 0 |

Executed `python -m pytest -q -ra` in each separate workspace; suites overlap. All skips are Spark-dependent. Mandatory test invocation `REQUIRE_SPARK=1 python -m pytest -q tests/unit/test_advanced_spark.py` exited 1 with `REQUIRE_SPARK=1 but PySpark is unavailable` (intentional fail-closed). No runtime certification. Active Python/JSON/TOML/YAML syntax checks passed. Notebook kernel execution not performed. New PySpark pattern example syntax checked, not runtime-tested. No new Azure cloud capability or Databricks official skill installation.

## Packaging
Historical AWS ZIPs and manifest remain byte-for-byte unchanged. Their hashes are verified before comparing canonical entry hashes to new packages; the original business code and Terraform files are unchanged. Repeated packaging and full-source LF/CRLF conversion tests passed for all four profiles; fixed metadata, stable entry ordering and no compression make binary hashes independent of zlib. New binary artifact hashes deliberately differ from v0.5 compressed archives; content regression is independent. The cause of Claude's particular Windows/Python 3.14 failure is not established because his outputs are unavailable. Matrix workflow tests Windows/Linux and Python 3.11/3.14, compares fingerprints of independently built outputs, and is **not executed remotely yet**. Python 3.14 is packaging diagnostics only. Local fingerprints collected using `python -m scripts.packaging_matrix --output ...` (see `history/packaging-fingerprints-v0.5.1.json`).

## Context and security
All 36 canonical skill entrypoints streamlined; originals preserved exactly under `references/full-procedure.md`. Native adapter pairs, four export profiles and eight roles retained. Context planner is read-only and advisory: tests check gate/profile candidate selection, story references, rejection of unknown/mismatched IDs and exclusion of history from export. No measured model-token savings or native assistant execution. Policy unit tests cover direct command denial, protected files, patches, malformed payloads and permitted examples; **do not execute the blocked command**, only evaluate synthetic hook input. Both native hook configurations require compatibility/trust and runtime smoke tests. Heuristics are not a security boundary or proof that arbitrary shell/MCP/SDK paths are controlled. Use least privilege and human review outside the agent.

## Release blockers and deferred scope
- Python 3.11/Java 17/PySpark mandatory execution; notebook kernel; real Windows setup and cross-environment CI results.
- Terraform offline validate and authorized DEV plan; no cloud apply.
- Native skill discovery, hook activation, actual task execution and cross-assistant handover in both Codex and Claude Code.
- Azure starters remain starters; full Databricks second reference is planned for v0.6. Delivery modes and capability-driven architecture remain later scope.

See `assistant-runtime-validation.md` for the acceptance procedure. Local tests do not approve G0–G6 or validate cloud infrastructure. Report all missing evidence as pending.
