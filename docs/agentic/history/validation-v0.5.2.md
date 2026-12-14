# v0.5.2 — Claude Code Native Foundation: validation evidence

## Scope and environment
Derived from the supplied v0.5.1 full ZIP (443 files); not a live GitHub checkout. Linux Python 3.13.5, OpenJDK 21, pytest/PyYAML/nbformat/boto3 available; Python 3.11, Java 17, PySpark, Terraform and Claude Code CLI unavailable. Supported project runtime remains Python 3.11/Java 17/PySpark 3.5.4. No repository pushes, cloud calls, external skills installation or deployment. Local certification is partial, not production readiness.

## Executed tests
| Workspace | Passed | Skipped | Failed |
|---|---:|---:|---:|
| v0.5.2 factory | 157 | 5 | 0 |
| Generated AWS Glue | 107 | 6 | 0 |
| Generated Azure Native | 105 | 5 | 0 |
| Generated Microsoft Fabric | 105 | 5 | 0 |
| Generated Azure Databricks | 105 | 5 | 0 |

Executed `python -m pytest -q -ra` from each workspace; overlapping suites, not unique test totals. All skips are Spark-dependent. Mandatory Spark command `REQUIRE_SPARK=1 python -m pytest -q tests/unit/test_advanced_spark.py` exited 1 because PySpark is unavailable. No synthetic expected values are evidence of Spark execution. Reproducible packaging tests, LF/CRLF and historical AWS canonical content regression passed as part of factory suite. All existing transformation Python and Terraform `.tf` assets are byte-identical to the supplied baseline. Local profile validation, four independent new project exports, selected-only native skills and eight agents passed. No cloud runtime execution or notebook kernel certification.

## Native Claude Code migration
25 common skills and 11 profile-specific skills are native `.claude/skills` procedures, 36 total across factory; selected projects contain 27 (AWS) or 28 (each Azure starter). Eight native subagent definitions remain. Root and scoped instructions consolidated into CLAUDE.md. Legacy compatibility configurations removed from active tree; migration inventory records retired files and relocated procedures, original source ZIP remains rollback baseline. Historical reports and original guides preserved separately from active context. No claim of observed native skill discovery, subagent dispatch, hook dispatch or end-to-end engineering execution.

## Security and capabilities
Single central JSON policy and generated settings checked for drift. Exact protected repository paths, known secret and outside-root restrictions, MCP denied by default, explicit reviewed read-tool allowlist option; not a sandbox and does not guarantee control of arbitrary SDKs, scripts or indirect commands. `python -m scripts.claude_preflight` ran successfully with actual local PATH interpreter (four synthetic subprocess cases, exit codes 0/2). No destructive command executed. Synthetic tests validate drift, protected paths, MCP decisions and known direct commands. Windows/Linux CI hook-smoke workflow is configured, not run remotely. Native settings based on documented command hook exec form and onFailure block; installed Claude version/trust/effective permissions must be checked by human. Actual Windows hook dispatch remains pending.

Capability catalog covers 18 named capabilities across four profiles, with explicit reference/starter/planned/not_supported maturity. No cloud certification or approval implied. Workpack capability requirements start empty. `--require-reference` can fail closed for absent reference coverage; advisory design assessment, not an automatic G2 gate. Existing Azure profiles remain engineering starters; Databricks full reference and external official skill integration remain v0.6 scope.

## Certification exercise and metrics
New synthetic Orders source and Customer/Order Analytics brief, proposed acceptance fixture (9 input, 3 accepted, 6 quarantined; ES EUR 20.00, UY EUR 20.00), summary checker and replay check. Fixture consistency and positive/negative summary checker tests passed; the actual Spark implementation is intentionally not pre-built, so a native Claude session must design and generate new code after human approvals. The checker validates summary content only; QA must review actual Spark data and execution logs. Metrics comparator tested on synthetic numbers only; actual token savings, quality, elapsed time and interventions not measured. See `assistant-runtime-validation.md` for G0–G6 and benchmark protocol.

## Release blockers / next actions
- Actual Python 3.11/Java 17 strict Spark and notebook execution on target Windows, native Claude Code smoke and engineering exercise; do not approve gates automatically.
- Terraform offline validate and separately authorized DEV plan. No apply/deploy.
- Windows/Linux remote CI matrix and hook smoke; verify effective native MCP and permissions.
- Run a controlled context benchmark; retain actual provenance. Delivery modes and extended capability model remain later scope.
- Complete Databricks reference in v0.6; Microsoft Fabric and Azure Native remain starters.
