# v0.5.0 — validation and release limitations

## Scope
Cloud-neutral factory reconstructed from the supplied v0.4 full archive, with four selectable profiles. Tested in a Linux build environment (Python 3.13.5, OpenJDK 21); the supported local baseline remains Python 3.11 / Java 17 / PySpark 3.5.4. PySpark and Terraform are not installed here. No cloud credentials, provisioning, deployment or external skill installation used.

## Executed tests
| Workspace | Passed | Skipped | Failed |
|---|---:|---:|---:|
| Factory (`python -m pytest -q -ra`) | 94 | 5 | 0 |
| Generated AWS Glue project | 51 | 6 | 0 |
| Generated Azure Native project | 49 | 5 | 0 |
| Generated Microsoft Fabric project | 49 | 5 | 0 |
| Generated Azure Databricks project | 49 | 5 | 0 |

Each generated project was initialized in an independent new directory, then tested with the same pytest command. These are separate executions of overlapping suites, not unique test totals. All skips are Spark-dependent. A mandatory execution check (`REQUIRE_SPARK=1 python -m pytest -q tests/unit/test_advanced_spark.py`) exited 1 with `REQUIRE_SPARK=1 but PySpark is unavailable`, as intended; skipped Spark cannot count as passing in strict mode.

Other checks: interactive wizard Azure/Fabric selection confirmed; explicit argument initialization and dry-run, invalid cloud/platform combinations, destination collision, selection guards, selected skills and role adapters, private input exclusion, independent project layout, local metadata validation and packaging for all four profiles. AWS build manifest and three reference deployment artifacts retain identical SHA-256 values compared with v0.4. Structural workpack checks pass for empty and synthetic examples; no gates approved. Notebook structure checked, kernel execution not performed. Historical validation evidence remains in the factory; see inventory `history/profile-evolution-v0.5-inventory.json` for preservation/moves/changes.

## Limits and next validation
- AWS retains its original Terraform, Glue and Lambda reference implementation. Runtime, Terraform validation and AWS deployment still require approved environments and evidence. PROD apply remains blocked.
- Azure Native (ADF/Synapse Spark), Fabric (OneLake/Lakehouse), and Azure Databricks (ADLS/Delta/Unity Catalog) are engineering starters. The plans are drafts, not provider deployment definitions. Source templates and local metadata/build actions are included; Azure source ZIPs are not deployable bundles or wheels. No Azure/Fabric/Databricks cloud workflow is enabled. No actual Delta writes, ADF/Synapse run, Fabric item deployment, Databricks bundle validation or official skill runtime validation occurred.
- Codex and Claude Code adapter files are checked structurally; neither assistant has been executed in this environment. Windows/PowerShell execution is not tested.
- The initializer validates a staging tree before publishing exclusive files into a newly reserved directory; it refuses existing destinations. An interrupted or failed publication can leave a partial new destination, which must be reviewed before retrying. It never cleans up an existing customer directory automatically.
- Local runtime tests, notebook execution, IaC checks and target runtime tests are release blockers. Profile selection is a design candidate until G2 human approval; it does not authorize cloud deployment. No production certification or support for arbitrary cloud providers is claimed.
