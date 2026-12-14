# Implement CI/CD and packaging

Use immutable artifacts, approved federated identity, environment approval, tests and least privilege. Never push or deploy without authorization.
Read CLAUDE.md and applicable standards. Report changes, evidence and blockers.

## Agentic SDLC v0.2

During planning specify packaging, OIDC, environment gates, rollback and evidence. At G4/G6 validate deployment readiness; actual deployment requires separate authorization. Never equate a workflow definition with a successful run.
Use the context plan to read only assigned records, relevant workflow and linked dependencies. Consult the playbook section on demand.

## v0.3 integration
For `create-sql-transformation`, verify `scripts.build_sql_bundle --check`, build and artifact contents. Ensure CI REQUIRE_SPARK=1 and notebook tests run. Do not release unverified artifacts or apply PROD.


## v0.5 platform boundary
Read the selected profile README and `docs/standards/platform-boundaries.md`. Run `scripts.profile validate` and consult stage candidates. A starter requires provider-specific design, implementation and actual runtime/release validation under approved stories. Do not assume that profile selection, local tests or build are cloud certification. No cloud operations or external skill installation without separate approval.

## RC9.2 observability
Review observability packaging, delivery, runbooks and alert ownership; no publication or cloud operation. See `observability-guide.md`.
