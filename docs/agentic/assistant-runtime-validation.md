# Acceptance runbook — runtime and assistant certification (pending)

## RC9.1 — Trabajar conversando con Claude

El flujo principal es lenguaje natural. Abre la misma raíz de la instancia y explica tu objetivo; Claude consulta el estado, elige agentes/skills y ejecuta los scripts permitidos mediante el runner del proyecto. Los bloques CLI son referencias técnicas, salvo los pasos señalados como humanos (aprobación, activación, sincronización, registro, actualización, publicación y DEV autorizado). No los memorices ni los ejecutes rutinariamente. Consulta [Conversational Playbook](conversational-playbook.md). Si el guard bloquea una acción, no lo eludas.

**Ejemplo de prompt:** «Comprueba qué se ha validado localmente y qué pruebas nativas o físicas siguen pendientes».


> **RC9 instance mode:** client paths and project CLI examples below are relative to the internal project. Keep the outer Code workspace open; use `python -m scripts.instance run scripts.<module> ...` from Claude (tests: `python -m scripts.instance run pytest ...`). Human-only actions, setup and Git use an independent human terminal; no Git required to bootstrap. External generation and release verification examples are legacy/synthetic standalone routes, not the RC9 default. See [Self-Contained Instance Guide](self-contained-instance-guide.md).

Execute only on approved synthetic data and separate non-production identities. Start from the v0.5.3 factory ZIP or reviewed Git commit. Record the exact commit, OS, Python/Java/Spark/Terraform, assistant versions, date, executor, exit codes, test reports, artifact fingerprints and blockers. Do not mark missing evidence as pass.

## A. Local runtime and AWS infrastructure validation

From the factory root, generate a fresh AWS project at a new independent path using `python -m scripts.init_project --name runtime-check --cloud aws --platform glue --destination <new-directory>`. Use the selected project's Python 3.11 / Java 17 and activate its venv. In PowerShell:

```powershell
.\scripts\setup.ps1
.\.venv\Scripts\Activate.ps1
python --version
java -version
$env:SPARK_LOCAL_IP = '127.0.0.1'
$env:REQUIRE_SPARK = '1'
python -m pytest -ra
python -m scripts.run_uc001
python -m scripts.profile run run-local
python -m scripts.profile run build
python -m ipykernel install --user --name accelerator-local
python -m scripts.execute_notebook --kernel accelerator-local --output logs/uc001-executed.ipynb
```

Require no runtime skip, 6 synthetic input rows = 3 clean + 3 rejected, ES=2/UY=1, and logical replay equivalence. Notebook results and package outputs are separate evidence. A failed runtime must remain a blocker. With Terraform and approved dependency network access, validate each AWS IaC folder locally (no backend or credentials):

```powershell
foreach ($dir in @('infrastructure/bootstrap','infrastructure/environments/dev','infrastructure/environments/uat','infrastructure/environments/prod')) {
    terraform "-chdir=$dir" init -backend=false -input=false
    if ($LASTEXITCODE -ne 0) { throw "init failed: $dir" }
    terraform "-chdir=$dir" validate
    if ($LASTEXITCODE -ne 0) { throw "validate failed: $dir" }
}
```

Terraform plan against a real DEV environment is a **separate** authorized operation with approved backend, exact variables and least-privilege identity. Run it manually/through authorized CI, review its resource changes; never apply as part of this test. No production credentials. Offline checks do not prove cloud execution.

## B. Native Claude Code engineering certification (pending human execution)

Create a separate fresh AWS project using the initializer and keep its workpack empty. Copy the authorized `docs/agentic/examples/claude-certification/source-brief.md` into `docs/discovery/inputs/` (synthetic only); fixtures are already in `data/samples/`. Preserve the existing customer demo. Start with the activated Python 3.11 terminal and `python -m scripts.claude_preflight`; verify `/doctor`, `/permissions`, `/hooks`, `/mcp`, native skills and eight subagents. Record actual observed versions/discovery and use no cloud identities. Verify hook smoke and denied MCP using harmless synthetic input, not a destructive action. Windows actual PATH check: run `Get-Command python`, `python --version` and `python -m scripts.claude_preflight` in the same environment that launches Claude. If hook fails, repair as human outside the session. Do not bypass.

1. G0: invoke `/discovery-assessment` with the authorized brief and inputs. Collect source locators, gaps, no invented rules; stop for human review.
2. G1: derive requirements, rules, UC and acceptance. Human reviews and records decisions.
3. G2: model capabilities, contracts, mappings, join cardinality, duplicate/reject policy, target grain, architecture, expected tests. Human approves only after reviewing.
4. G3: produce a new vertical slice backlog with linked stories/tests, dependencies and allowed paths. Human approves scope.
5. G4: assign an actual ready story to Claude. Use native `data-engineer` plus selected skills; implement new order transformations and tests, run strict Spark, local packaging. No edits to acceptance fixture/checker, policy, approvals or existing business code unrelated to the story. Record code diff and actual subagent activity.
6. G5: a human reviews the new candidate code and tests, then creates a clean local Git commit with the trusted acceptance checker, inputs and fixture tracked. Outside Claude, run the two-attempt data verifier below in a fresh external output directory. Review actual logs, datasets, test results and `validation.json`. A matching summary alone is never acceptance. Security reviews changes; human decides acceptance.
7. G6: local packaging, offline Terraform validate from section A and release readiness. Actual authorized DEV plan is separate. No deployment. Record blockers and human decision.

Prompt for each new session: `Read CLAUDE.md and current status; run the context planner for the actual gate. Work only on the approved task and linked records. Use the native skills and appropriate subagents. Stop at the next human decision. Report actual tests, context use and missing evidence. Do not approve gates, deploy or push.`

## C. Context evaluation protocol

Compare a reviewed v0.5 or v0.5.1 snapshot with v0.5.3 in separate fresh synthetic projects, both using Claude Code, same model, task input hashes, model settings and permissions. Use at least three equivalent tasks/runs where practical; retain observed session evidence (redacted, authorized) and note cache state, model/configuration and actual native delegation. Record input/output/cache tokens separately if available, elapsed seconds, human interventions, rework and test acceptance. Use `metrics-template.json` in the certification example; copy to ignored logs and enter actual observations, leave unavailable metrics null. `python -m scripts.certification_evidence compare --baseline logs/baseline.json --candidate logs/candidate.json` computes comparable deltas, not causal proof. Identical task input does not guarantee identical context or stochastic outcomes. Do not infer token savings from markdown word counts or fabricate metrics. No benchmark or native Claude run is performed by this release itself.

## D. Data-based acceptance — v0.5.3

This replaces the previous summary-only acceptance command. `scripts.certification_evidence check-summary` is now diagnostic only (the old `verify --summary` command no longer exists). Use `scripts.validate_execution` for physical verification. The supplied case remains unimplemented: Claude must produce `scripts/run_customer_orders.py` and new pure transformations/tests at G4 using the exact physical output contract appended to `source-brief.md`. Do not modify the checker, expected fixture, input CSVs, policy or certification tests. Do not import the QA oracle in candidate code.

After G4, the human reviews source and tests, commits a clean Git snapshot locally, and starts an independent QA session outside Claude. Ensure no cloud credentials or production access, use an isolated disposable OS account/environment and review the candidate code before running arbitrary generated Python. The runner is not a sandbox. The candidate must be tracked; the runner records all tracked file SHA-256 values as read locally, the commit, actual interpreter/runtime versions, arguments, UTC timestamps, two process exit codes and hashes of each output file and log. Ignored customer workpacks are not part of this source snapshot; retain the human approvals separately. Use an external new output directory, never an existing directory. Review private evidence before sharing it.

```powershell
# Human-operated, from generated AWS project after reviewing/committing candidate
python -m pip install -e '.[test,spark,notebook,parquet]'
python -m scripts.claude_preflight
$env:REQUIRE_SPARK = '1'
$env:SPARK_LOCAL_IP = '127.0.0.1'
python -m pytest -ra
if ($LASTEXITCODE -ne 0) { throw 'Strict tests failed' }
python -m scripts.validate_execution run --destination C:\dev\retail-evidence-001
if ($LASTEXITCODE -ne 0) { throw 'Certification failed; inspect retained logs' }
python -m scripts.validate_execution verify --run-dir C:\dev\retail-evidence-001
```

Do not create `retail-evidence-001` in advance. On failure retain the directory for investigation and use a **new** destination for the next run. Do not retry by deleting evidence. Verification uses the same clean commit, same working-tree bytes and recorded paths; moving the repo/run requires a new run. The two candidate subprocesses use the exact same inputs and independent output directories. `first.log`, `replay.log` and `execution.json` are produced by the runner, not by the candidate; `validation.json` is written only if data and receipt checks pass. The independent verifier reads physical Parquet parts using PyArrow and recomputes record-level expected values using Python CSV/Decimal/date logic, without importing candidate Spark code. It compares all five datasets, exact keys, values, schema, multiplicities and rejects, both runs, reconciles nine orders, and independently recalculates the country totals. It rejects missing files, wrong schema, tampered logs/data, nonzero exits, wrong replay and dirty/changed source. The expected summary is checked against the oracle, not used as proof. Tests include negative cases with correct counts but wrong values. An absent dependency fails verification, never silently falls back to summaries.

This is integrity checking within a trusted execution environment, **not** cryptographic attestation of the runner, proof of Spark execution, proof of Claude dispatch or automatic human approval. A party with arbitrary write access could forge both outputs and receipts. Keep acceptance source and runner under independent QA/human control, use protected reviewed commits, and preserve the original stdout/stderr and native Claude session evidence in separate protected storage. Inspect the actual code and logs to verify Spark was used, run strict Spark tests, inspect notebooks and Terraform checks from section A, and observe native Claude activity from section B. No cloud deployment. `data_checks_passed` and `logical_replay_matches` are narrower claims than production/runtime/assistant certification; final acceptance remains a human decision.
