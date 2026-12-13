# RC5 validation — 2026-12-13

## Scope and baseline
RC5 Microsoft Data & AI Foundation and Enterprise CI/CD, derived from the exact RC4 + Project Setup Wizard distribution (565 files). No existing file removed. The original platform-specific reference assets were preserved; the new Azure knowledge pack extends the shared Azure asset set. Current active RC5 validation is this file; the inherited `VALIDATION.md` pointer is retained as historical RC4 context to preserve the audited source snapshot. RC5 is a release candidate, not an enterprise or cloud certification.

## Observed results
Linux, Python 3.13.5. Final factory `python -m pytest -q`: **309 passed, 6 skipped, 0 failed**. The RC5-focused suite had 18 passed (includes the 12 provider/profile combinations, two discovery decisions and stale-review rejection, wizard, knowledge pack subprocess, artifact tamper, Draw.io). The knowledge tests in a generated Azure Native project: **13 passed**. The tests overlap and must not be added together as unique tests.

Default GitHub local release matrix (fresh generated projects; tests, two builds, three SQLite batches and replay, independent evidence audit):

| Profile | Passed | Skipped | Failed |
|---|---:|---:|---:|
| AWS Glue | 202 | 8 | 0 |
| Azure Databricks | 217 | 9 | 0 |
| Microsoft Fabric | 224 | 7 | 0 |
| Azure Native | 227 | 7 | 0 |

All four local reports passed; same physical SQLite hash and logical state, 3 orders, revenue 4250 minor units, watermark 3, replay unchanged. `artifact_integrity_rechecked` and `selected_source_binding_rechecked` true. Four additional Azure DevOps projects each passed provider validation, profile validation, metadata validation and build (not a remote Azure pipeline run). The existing-provider option was tested in the factory combinations and has no competing CI YAML. A generated Azure Native project with Azure DevOps was committed to a local synthetic Git repository; bounded source scan returned zero findings, build artifact seal/verify succeeded, and synthetic knowledge release prepare/validate succeeded against its real commit SHA. No remote was configured or pushed.

Knowledge lab: actual synthetic landing file and SQLite source, 3 initial chunks and 2 final chunks, database watermark 2→3, ACL revocation and deletion passed, replay passed. Group A matching results 2→0, group B 1→2. Index payload SHA-256 `6c5918a8e61218b67445dcb55bdaa2b4aaafa6bc5265c3865526f2f0403413b9`. REST Graph, Blob and Search protocols tested via mocked transport, not real services. No embedding service called; local retrieval is keyword-based with synthetic ACLs. The Draw.io DAG generator produces deterministic editable XML, tested structurally; visual rendering not checked.

Wizard: backend tests verify actual project creation and provider selection, no overwrite and snapshot binding. English interface JavaScript syntax checked. Spanish standalone guide: 44 chapters, 149 checklist items total, provider and platform filters, generated commands for Azure DevOps, no JavaScript errors in headless Chromium with HTML injected. Native Windows/Mac browser launch and file-based persistence not certified. Launcher changed from CHOICE to SET /P to avoid the previous prompt issue, not verified on Windows.

## Explicit limitations and next validation
Strict `scripts.release_check matrix --tier runtime` failed preflight for all four profiles: PySpark and PyArrow absent, Delta Spark absent for Azure. Python 3.11/Java 17 baseline, Terraform provider schema/init/validate, Databricks bundles, actual native Claude execution, GitHub/Azure DevOps remote CI/CD and all managed cloud endpoints remain unverified. New knowledge Terraform root is included in selected CI validation when Terraform strategy selected; prior strict release checker still enumerates the original roots, and the optional knowledge root must be checked separately. No production authorization or cloud costs incurred.

- Provider selection generates CI with artifact publication. Azure Repos requires external Build Validation policy. GitHub and ADO optional Search CD are manually queued, DEV only, synthetic new index per revision; protected environment, private runner, federated identity, real access and cost approvals must be configured by a human. The workflow path exists but has not run remotely. Native AWS/Databricks/Fabric/ADF publishing remains operator-mediated; the retained AWS GitHub Terraform workflow needs customer-specific exact plan approval. Existing CI/CD emits no workflows. No universal CD or production promotion automation.
- Secure infrastructure is a DEV reference requiring existing RG/subnet/DNS and principals, not a corporate landing zone. Terraform provider schema unverified. No Bicep generator. Terraform validation is retained for original profiles even when using existing infrastructure; selecting existing does not delete reference templates.
- Real Graph/SharePoint effective ACL resolution, group/inheritance/sharing links, authenticated query backend, durable checkpoints, throttling, live SQL Server connection, actual embedding provider, PDF/Excel extraction, RAG, scaling, monitoring and recovery require project-specific design and verification. A synthetic ACL filter is not authorization enforcement. A separate security and end-to-end DEV pilot must precede real data use.
- Existing RC4 implementation repos are not automatically migrated. New projects can choose either provider, and neutral discovery records the decision in the reviewed snapshot. No automatic migration between CI providers after activation. GitHub default retained for old CLI calls; Wizard Discovery defaults pending.
- No real client data, access credentials, GitHub publication, cloud provisioning, production deployment, or human gate approval performed.
