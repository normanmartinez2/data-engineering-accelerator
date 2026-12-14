> RC4: use the neutral inception flow first if platform or cases are unknown. Profile activation creates the reviewed roadmap workpacks as drafts; select one with `scripts.increment list`. This RC3 DEV contract remains applicable.

## RC9.1 — Trabajar conversando con Claude

El flujo principal es lenguaje natural. Abre la misma raíz de la instancia y explica tu objetivo; Claude consulta el estado, elige agentes/skills y ejecuta los scripts permitidos mediante el runner del proyecto. Los bloques CLI son referencias técnicas, salvo los pasos señalados como humanos (aprobación, activación, sincronización, registro, actualización, publicación y DEV autorizado). No los memorices ni los ejecutes rutinariamente. Consulta [Conversational Playbook](conversational-playbook.md). Si el guard bloquea una acción, no lo eludas.

**Ejemplo de prompt:** «Selecciona la historia aprobada, implementa y prueba localmente; prepara DEV sin ejecutarlo y muestra las evidencias pendientes».


> **RC9 instance mode:** client paths and project CLI examples below are relative to the internal project. Keep the outer Code workspace open; use `python -m scripts.instance run scripts.<module> ...` from Claude (tests: `python -m scripts.instance run pytest ...`). Human-only actions, setup and Git use an independent human terminal; no Git required to bootstrap. External generation and release verification examples are legacy/synthetic standalone routes, not the RC9 default. See [Self-Contained Instance Guide](self-contained-instance-guide.md).

# RC3 — DEV execution and incremental workpack contract

## Boundaries
This is an operator-mediated feedback loop, not an autonomous deployment system. The factory has no cloud identity. A generated project exports one provider adapter. Claude may plan, implement, test locally, build, prepare a run and inspect sanitized evidence offline. A separate human-controlled OS account/session publishes reviewed artifacts, starts and observes pre-existing DEV workloads and preserves evidence. Use actual cloud IAM/RBAC and protected storage; hooks and local YAML are not security boundaries. Never give the assistant credentials. No UAT/PROD dispatch, arbitrary run parameters, automatic retries, resource provisioning or deployment. Approved DEV bindings must point to nonproduction resources; the broker cannot prove a resource's classification from its name. Cost and network readiness are human-reviewed references, not API-enforced budgets. No automatic log retrieval or arbitrary data query.

## Workpack
Create in a generated project: `python -m scripts.increment create --id INC-001-customers --title "Customer Analytics"`. Use `--depends-on INC-001-customers` for a later increment. G3+ requires upstream G5 approval and revalidation. The legacy root YAML remains for compatibility; RC3 commands require the increment ID. Foundation decisions are reused by reference, not automatically approved. `status` and `list` show records; `check --id ... --gate G0` through G6 checks readiness. Keep one current human approval per gate; archive and invalidate affected approvals on change. No automatic approval.

At G3 an authorized human reviews `validation-plan.yaml`. Example shape (illustrative, replace IDs, file paths and date with actual records):

```yaml
target: dev
reviewer: null
reviewed_at: null
uat_required: false
uat_reason: Synthetic DEV-only lab, no business UAT required
stories:
  US-001:
    artifacts: [src/platform_runtime/dev_bronze_story.py, notebooks/platform/dev_customers_bronze.py]
    levels:
      unit: [TC-001]
      dev-story: [TC-002]
    replay_required: true
  US-002:
    artifacts: [src/datalake/customer_silver.py]
    levels:
      unit: [TC-003]
      dev-story: [TC-004]
    replay_required: true
  US-003:
    artifacts: [src/datalake/customer_gold.py]
    levels:
      unit: [TC-005]
      dev-story: [TC-006]
      dev-pipeline: [TC-007]
      dev-use-case: [TC-008]
    replay_required: true
```
Paths for future code need not exist until the story runs. Each story needs a unit level and full coverage of its planned test IDs. DEV increments need all four levels across the increment; individual stories need only applicable levels. Local-only target `local` requires unit evidence, no DEV/UAT claims. A real cloud use case cannot be certified by choosing local. Use the normal artifact catalog for source/requirements/mappings/stories/test schemas. All approval and validation-plan fields are human-owned. Gate check success is not a gate approval.

## Environment registration (operator only)
Edit `docs/project/foundation/environments.yaml` after confirming actual environment and access. Example Databricks binding (deliberately invalid placeholders):

```yaml
schema_version: 1
LOCAL: {status: available}
DEV:
  status: not_ready
  profile: azure-databricks
  reviewer: null
  reviewed_at: null
  readiness:
    identity: null
    network: null
    compute: null
    source: null
    target: null
    cost: null
  resources:
    customers-bronze:
      binding:
        host: https://adb-<workspace-number>.<shard>.azuredatabricks.net
        job_id: 0
      sources: [approved-source-reference]
      targets: [approved-target-reference]
      deployment_ref: reviewed-job-configuration-reference
UAT: {status: unconfigured}
PROD: {status: unconfigured}
```
Set `ready` only after review. Replace six readiness values with actual evidence locators, not secrets. Use exact provider resource IDs, explicit source/target references and reviewed deployment reference. These references constrain the plan but are not an inspection of job code or actual access. Ensure workload configuration, default parameters, compute identity, timeouts, max concurrency and costs outside the broker. Keep sources read-only and writes restricted to dedicated DEV resources. Set provider budget and quotas; `max_runs` is an additional local submission count, not monetary control. Do not edit binding while runs are in flight. Observation may be blocked by a changed binding; use independent operator/provider reconciliation, never invent a receipt.

Binding fields (exact keys, no arbitrary URLs/parameters):

| Profile | Binding | Existing workload |
|---|---|---|
| aws-glue | account_id (12 digit string), region, job_name | Glue job; STS account checked |
| azure-databricks | host (public Azure workspace HTTPS host), job_id (positive integer) | Jobs API 2.2 existing job |
| azure-fabric | workspace_id, item_id (GUIDs), kind (`notebook` or `pipeline`) | Fabric job instance |
| azure-native | subscription_id (GUID), resource_group, factory, pipeline | ADF pipeline (which may call Synapse) |

Provider API references: [Glue StartJobRun](https://docs.aws.amazon.com/glue/latest/webapi/API_StartJobRun.html), [GetJobRun](https://docs.aws.amazon.com/glue/latest/webapi/API_GetJobRun.html), [Databricks Jobs API](https://docs.databricks.com/api/azure/workspace/jobs), [Fabric job scheduler](https://learn.microsoft.com/en-us/rest/api/fabric/core/job-scheduler), [ADF create run](https://learn.microsoft.com/en-us/rest/api/datafactory/pipelines/create-run), [ADF get run](https://learn.microsoft.com/en-us/rest/api/datafactory/pipeline-runs/get). Actual provider authentication and API compatibility require authorized DEV testing.

## DEV grant (human only)
Run `python -m scripts.dev_run environment-hash` after environment review. Copy the exact `environment_sha256` from output to the increment's `dev-authorization.yaml`. Example shape; reviewer and dates must be real and active:

```yaml
reviewer: null
reviewed_at: null
expires_at: null
max_runs: 8
environment_sha256: null
workloads:
  customers-bronze:
    story: US-001
    levels: [dev-story]
  connectivity-check:
    story: null
    levels: [spike]
```
Only list existing resources; remove unused spike alias. A spike needs G0/G1 approval and reviewed G1 records, but not G2 approval. A story requires G0–G3 approvals, a valid plan, ready/in-progress/done story and accepted dependencies. Changing environment bytes invalidates grant. Grant renewal does not reset cumulative attempt count. A failed/ambiguous submission consumes an attempt. Never delete runs to reset quota.

## Execution
Review exact artifact versions and publish using existing platform workflows or UI from a restricted operator identity. For Databricks build the wheel and import the source notebook; create a dedicated job task and default parameters (see practical guide). No automatic deployment from this broker. For other platforms create a dedicated existing job or notebook/pipeline using the existing release artifacts and platform guide. Use the exact reviewed deployment reference in the environment catalog.

From project root, offline:

```powershell
$p = python -m scripts.dev_run prepare --increment INC-001-customers --workload customers-bronze --level dev-story --story US-001 --revision-ref reviewed-commit-or-release-id | ConvertFrom-Json
$p | ConvertTo-Json -Depth 10
```
Replace revision with actual reviewed revision. Stop on nonzero exit; inspect the full plan, sources, targets, artifact hashes and confirmation hash. Only in a separate operator shell (never agent process) authenticate with restricted AWS identity or short-lived audience-appropriate `DEA_DEV_ACCESS_TOKEN` for selected Azure provider. Obtain it via your organization's approved identity process, never put it in docs, args, logs, Git or prompt. Operator must verify identity, audience, workspace, job default config and deployed revision; the code does not attest deployed bytes. Then execute same parameters with `start`, `--attempt RUN-001-bronze`, `--confirm <reviewed confirmation_sha256>`. Example:

```powershell
python -m scripts.dev_run start --increment INC-001-customers --workload customers-bronze --level dev-story --story US-001 --revision-ref reviewed-commit-or-release-id --attempt RUN-001-bronze --confirm $p.confirmation_sha256
```
After provider retry delay, operator uses `python -m scripts.dev_run observe --increment INC-001-customers --attempt RUN-001-bronze` to obtain one observation; repeat only as appropriate and within provider limits until terminal. No automatic polling or resubmission. If submission uncertain, reconcile in provider UI before starting anything else. `python -m scripts.dev_run verify --increment INC-001-customers --attempt RUN-001-bronze` verifies stored receipt integrity offline. `succeeded` = provider status only. All receipts are unsigned; exact local hashes do not prove cloud artifact equivalence, authenticity, correctness or approval. Keep separate trusted evidence and provider run references.

## Story review
Independent QA reads actual data in DEV, checks records, schema, reconciliation and replay if planned. Preserve sanitized report under increment `qa/`, outside agent write permissions. For unit review run approved tests in LOCAL (or DEV if plan permits), store output. Draft the review record offline:

```powershell
python -m scripts.increment review-draft --id INC-001-customers --story US-001 --level dev-story --artifact docs/project/increments/INC-001-customers/qa/bronze-qa.json --attempt RUN-001-bronze
```
For unit use `--level unit` and omit `--attempt`; actual report path required. The output is unreviewed, not approval. Human QA appends it to `qa-reviews.yaml` under `reviews`, sets `result: passed` only after inspecting evidence, `reviewer`, timezone-aware `reviewed_at`, `execution_environment` (LOCAL or DEV for unit; DEV otherwise), and `checks` (unit: code-review, tests; DEV: physical-data, schema, reconciliation, plus replay if required). Record actual EV rows in `evidence.yaml` for each TC (artifact catalog). Human marks story done after review. `python -m scripts.increment story-check --id INC-001-customers --story US-001` requires current artifact hashes, required checks and latest passing test evidence. A subsequent run of same story/level or code change requires new review. Independent QA, not the command, decides whether report contents prove correctness. No QA signature or identity authentication in YAML.

For integration and use-case levels run the reviewed existing workload(s), with their own aliases and grant levels, then same independent review. A human-approved G4 comes only after all stories and required levels are ready. If UAT required, use external controlled deployment/run, then append independent UAT review in `uat-review.yaml`: `review` with result, reviewer, reviewed_at, source_sha256 (mapping story IDs to artifact hash maps), artifact_ref inside qa/, artifact_sha256. No automated UAT promotion. G6 requires human release authorization separately from readiness check.

## Operational limitations
Local receipt chain verifies consistency, not signatures. A sufficiently privileged actor can rewrite all receipts. QA reports are reviewed manually; the broker does not authenticate data or recompute arbitrary business tests. Maintain independent permissions, immutable provider logs and review records. Source changes are detected for the declared artifact set only; include actual dependencies in the plan. No automatic cloud publication, no arbitrary log/data extraction, no managed cloud verification in RC3 delivery. Tests use synthetic responses. Windows/Claude native runtime and physical Spark/Delta still need actual certification. Do not use the example as a production ingestion implementation.

## RC9.2 — Observability with Claude
Pide: «Utiliza Observability Engineer para revisar los requisitos confirmados, diseñar la solución de logging y preparar las actividades de la fase actual. No apruebes ni despliegues». Sigue `docs/agentic/observability-guide.md` (ruta desde la raíz). Los siete procedimientos son capacidades de diseño/ingeniería, no servicios cloud desplegados. Aplica gates y operaciones humanas existentes; evidencia autorizada únicamente.
