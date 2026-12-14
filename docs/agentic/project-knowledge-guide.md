# RC6 — Living Project Knowledge Base

## RC9.1 — Trabajar conversando con Claude

El flujo principal es lenguaje natural. Abre la misma raíz de la instancia y explica tu objetivo; Claude consulta el estado, elige agentes/skills y ejecuta los scripts permitidos mediante el runner del proyecto. Los bloques CLI son referencias técnicas, salvo los pasos señalados como humanos (aprobación, activación, sincronización, registro, actualización, publicación y DEV autorizado). No los memorices ni los ejecutes rutinariamente. Consulta [Conversational Playbook](conversational-playbook.md). Si el guard bloquea una acción, no lo eludas.

**Ejemplo de prompt:** «Busca las decisiones confirmadas sobre seguridad con sus fuentes» o «Quiero incorporar este transcript; solicita autorización y clasificación antes de leer».


> **RC9 instance mode:** client paths and project CLI examples below are relative to the internal project. Keep the outer Code workspace open; use `python -m scripts.instance run scripts.<module> ...` from Claude (tests: `python -m scripts.instance run pytest ...`). Human-only actions, setup and Git use an independent human terminal; no Git required to bootstrap. External generation and release verification examples are legacy/synthetic standalone routes, not the RC9 default. See [Self-Contained Instance Guide](self-contained-instance-guide.md).

**Project knowledge, not the RC5 Microsoft Data & AI Foundation delivered to customers.** This is a local, platform-independent subsystem for the engineering team. It runs in neutral Discovery or a generated implementation workspace (AWS Glue, Azure Native, Fabric, Databricks). No cloud provisioning, live MCP connection, scheduler, vector search or background ingestion is added. No standalone LLM API key is required; Claude Code performs semantic interpretation from natural-language requests and selected read-only skills; ingestion and human review retain explicit authorization and manual workflows. Python performs deterministic operations and never calls the model or the cloud.

## Architecture and storage

```text
Authorized files / exported email-chat / transcript / manually supplied text
   -> knowledge/inbox/ (private, ignored)
   -> scripts.project_kb ingest: normalize, hash, secret heuristic
   -> source lines -> knowledge-ingestion + knowledge-curator (Claude, read-only)
   -> register: evidence-linked candidate, duplicate/conflict detection
   -> knowledge-impact-analyst -> propose exact Markdown patch
   -> human record-review -> human change-review -> human sync
   -> reset/review affected gates -> human acknowledge -> normal checks
   -> search/context -> next gate or increment
```

`knowledge/private/state.json` is the canonical local ledger (JSON schema 1); source text, evidence excerpts, records, decisions, proposed patches, reviewer metadata and event history are private by default. `knowledge/.index/knowledge.sqlite` is a disposable FTS5 index rebuilt from records. `knowledge/inbox/` is for authorized working copies and intermediate JSON. Git tracks only `knowledge/README.md` and the generic configuration/implementation. Do not force-add private paths or export them through release artifacts. Reviewed, sanitized engineering documents may be versioned separately according to the customer's policy. The ledger is not itself a shared Git repository: use approved protected backups and explicit handoff. Do not store credentials. The factory has no client KB.

`config/knowledge.yaml` is a protected fixed schema. The CLI limits individual sources to 10 MiB and the ledger to 50 MiB; SQLite FTS5 is required for text search. No cloud identity, server, embeddings or database service is necessary. Python 3.11–3.14 and PyYAML suffice for text ingestion. Optional extraction dependencies: in implementation, `python -m pip install -e ".[knowledge]"`; in neutral discovery (no pyproject), `python -m pip install "pypdf>=5,<7" "python-docx>=1,<2" "openpyxl>=3.1,<4" "python-pptx>=1,<2"`. Use an approved dependency source. Windows paths are expressed relative to the project root using `/`.

| Format | Local parser scope |
|---|---|
| TXT, MD, CSV, JSON, YAML, LOG, VTT, SRT | UTF-8 text; no execution or evaluation |
| EML | Text body and selected headers; no attachments or HTML-only mail |
| PDF | Optional pypdf, text layer only; no OCR |
| DOCX | Optional python-docx, paragraphs and tables |
| XLSX | Optional openpyxl, bounded sheet cells, cached values, no formula execution |
| PPTX | Optional python-pptx, slide shape text; no image/diagram semantics |
| MSG, audio/video, scanned PDFs, screenshots, diagrams as images | Export approved text or transcript first; native ingestion not implemented |

Use a trusted offline parser environment for untrusted binaries. Parser limits and credential detection are partial safeguards, not malware scanning, DLP or sandboxing. Cloud-based model processing is distinct from local storage; obtain client authorization for any content sent to Claude. Use an isolated customer workspace/account and OS-level permissions. No cross-project aggregation.

## Daily workflow (Claude Code)

1. Place an authorized copy in `knowledge/inbox/` (create it if absent). For example, a Teams transcript `workshop.txt`, Outlook `.eml`, or exported chat `.txt`.
2. Open Claude Code at the generated project root and invoke `/kb-ingest knowledge/inbox/workshop.txt`. Tell Claude which classification and source type apply, and explicitly authorize reading/model processing. For a decision stated in chat, invoke `/kb-ingest` and provide authorized text; use an ignored file rather than passing confidential data via command-line arguments/history.
3. Claude invokes the deterministic CLI, extracts evidence using its three KB subagents and registers candidate JSON. It reports contradictions and proposes patches; it never confirms decisions or changes approved documents.
4. Review the report and use a separate human terminal for the review/sync commands below. A decision asserted in an email is not automatically an approved project requirement.
5. Resume work with `/kb-context` or `/kb-search` in the relevant increment, then use normal gate checks and human approvals.

## Reproducible local walkthrough (synthetic)

Run from a generated project, not the factory. Create `knowledge/inbox/workshop.txt` containing exactly:

```text
The proposed Bronze retention period is 365 days.
The project architect requests a review of the storage design.
```

```sh
python -m scripts.project_kb status
python -m scripts.project_kb ingest --file knowledge/inbox/workshop.txt --kind transcript --classification internal --authorized
python -m scripts.project_kb source --id <SRC-ID>
```

The returned `SRC-<sha256>` is derived from raw source bytes. The normalized lines have their own digest. Re-ingesting the same bytes does not create another source. Different labels are recorded as aliases. A new copy with changed bytes is a new source. Raw binaries are not copied into the ledger, and no content is uploaded by Python. The normalized text may be confidential; source retrieval is explicit.

Create `knowledge/inbox/candidates.json` (Claude usually generates it):

```json
[
  {
    "category": "requirement",
    "key": "bronze.retention",
    "statement": "Bronze retention proposed at 365 days",
    "line_start": 1,
    "line_end": 1,
    "quote": "The proposed Bronze retention period is 365 days.",
    "scopes": ["global"]
  }
]
```

```sh
python -m scripts.project_kb register --source <SRC-ID> --file knowledge/inbox/candidates.json
python -m scripts.project_kb search --query "bronze retention" --include-candidates
python -m scripts.project_kb status
```

Category: `fact`, `decision`, `requirement`, `stakeholder`, `risk`, `assumption`, `action`, `question`, `meeting`. Use a stable lower-case topic key (e.g. `bronze.retention`) and exact quote/range; scopes are `global` or a list of existing increment IDs. IDs are deterministic digests of the evidence-linked candidate. Identical candidate re-registration is idempotent. Independent sources supporting the same statement remain distinct evidence; semantic deduplication and differing topic keys require Claude/human analysis. Same key + overlapping scope + different statement is a possible conflict, not a proof of contradiction. The actual statement is not verified by a quote match alone.

### Human review and supersession

Only the human reviewer executes:

```sh
python -m scripts.project_kb record-review --id <KB-ID> --decision confirmed --reviewer "Data Architect" --reason "Approved retention decision; workshop record checked"
```

Alternatively `--decision disputed` or `rejected`. To confirm a conflicting candidate, explicitly include `--supersedes <OLD-KB-ID>` for each conflicting confirmed record; supersession requires identical scopes and preserves old records/history. If scopes differ, resolve the scope manually; the CLI refuses silent cross-scope supersession. Pending proposals do not make a confirmed fact an approved gate. A confirmed KB record is supporting evidence, not a formal gate or release authorization.

### Living documentation (exact reviewed patch)

Suppose `docs/project/foundation/architecture.md` contains `Bronze retention: 90 days.` exactly once. If not, use its actual content or create the initial draft through the ordinary architecture workflow. Claude creates `knowledge/inbox/patch.json`:

```json
{
  "rel": "docs/project/foundation/architecture.md",
  "old": "Bronze retention: 90 days.",
  "new": "Bronze retention: 365 days.",
  "reason": "Confirmed retention requirement; evaluate storage costs and affected increments"
}
```

```sh
python -m scripts.project_kb propose --id <KB-ID> --file knowledge/inbox/patch.json
python -m scripts.project_kb change --id <CHG-ID>
```

Proposal binds the exact target bytes, before/after hashes, linked record, scope, patch and reason. A foundation patch is global; an increment narrative patch applies to that increment. Allowed targets: foundation `architecture.md`, `security.md`, `discovery.md`; existing increment `architecture-review.md`, `requirements-summary.md`, `source-inventory.md`, `discovery-assessment.md`, `backlog.md`, `implementation-plan.md`, `dependencies.md`. No automatic creation of new artifacts, code or infrastructure, no changes to YAML requirements/contracts, ADR approval state, gates, validation plans, evidence, DEV grants or CI/CD config. Impact analyst must report all such structured changes for ordinary human change control; they are outside the automatic patch mechanism.

Human in separate terminal:

```sh
python -m scripts.project_kb change-review --id <CHG-ID> --decision approved --reviewer "Data Architect" --reason "Reviewed exact patch and impact" --hash <REVIEW-SHA256>
python -m scripts.project_kb sync --id <CHG-ID>
```

Approval requires a confirmed record and unchanged target. Sync checks patch hash and target; no overwrite of concurrent edits. Reject/cancel a pending or approved-but-not-applied patch with `change-review --decision rejected` and the same review hash. Review the diff, identify impacted contracts/stories/architecture and follow existing human Change Control. Approved/applied patches block affected increment readiness, story acceptance and DEV prepare (through ordinary gate checks). At sync the system snapshots existing approved gate IDs; it never changes the gates. Human resets stale affected approvals or records a fresh reviewed gate decision before acknowledging. Conservative scope: all existing approved gates in the affected increment(s), including all increments for global changes. Use the ordinary `increment check` after acknowledgement to re-evaluate and reapprove gates; this is not automatic certification. Provide an actual review/evidence reference:

```sh
python -m scripts.project_kb acknowledge --id <CHG-ID> --reviewer "Data Architect" --reason "Impacts reviewed; stale gates reset for revalidation" --evidence "CHG review minutes and gate reset record"
python -m scripts.project_kb audit
```

The reviewer/evidence fields are local attestations, not signed identities. An acknowledgement removes the KB blocker, never grants gate/QA/UAT/release approval. If another approved decision changes without a KB patch (e.g. formal YAML), human must use existing change control to reset/revalidate affected gates; RC6 does not automatically infer a machine-readable impact graph from free text.

## Search, context and skills

```sh
python -m scripts.project_kb search --query "retention bronze"
python -m scripts.project_kb context --gate G2 --increment INC-001-customers --query "retention storage"
python -m scripts.project_kb rebuild
python -m scripts.project_kb status
python -m scripts.project_kb audit
```

FTS5 token search (OR across terms, ranked), confirmed-only by default; `--include-candidates` includes explicitly marked candidate/disputed records. Context filters global + actual increment, optionally by search terms, and includes blocker IDs. `--story` labels the request; it does not implement a semantic story dependency graph. Use `--limit` to bound results. `--gate discovery --increment global` retrieves global records. The existing context planner emits only the retrieval command, not confidential content; agents must retrieve on demand. Global scope can include blockers from any increment. Rebuild regenerates the SQLite index from the canonical ledger. Audit checks evidence and target drift, not factual accuracy. A later legitimate document edit may trigger drift; investigate, do not overwrite or bypass approvals.

| Skill | Usage |
|---|---|
| `/kb-ingest` | Main entry, authorized source → candidates → impact report |
| `/kb-search` | Find records and original line references |
| `/kb-context` | Prepare scoped context for a gate/story |
| `/kb-review` | Present conflicts and human review commands |
| `/kb-sync` | Present human-only sync and revalidation workflow |
| `/kb-status` | Counts, conflicts, change states |
| `/kb-audit` | Check integrity and document drift |
| `/kb-rebuild` | Rebuild disposable full-text index |
| `/kb-export` | Explain human-only private JSON export; explicit authorization |

The three agents `knowledge-ingestion`, `knowledge-curator`, `knowledge-impact-analyst` are read-only and return proposals. They do not execute decisions or automatically run in the background. Use `python -m scripts.project_kb export --authorized` only in a separate human terminal and direct stdout to an approved private destination; output may contain sensitive quotes. No automatic transfer to Git, email or cloud.

## Discovery → activation → G0–G6

The ledger is available before technology selection. If it exists, the exact `knowledge/private/state.json` is included in the existing Inception review hash and copied only in a reviewed activation into a new workspace of the same project. Review all private content and authorize its transfer; no inbox or index is copied. A later ingestion invalidates the discovery review. Resolve approved/applied changes before review. No knowledge changes to the activated project retroactively change the reviewed discovery snapshot. Legacy RC4/RC5 discovery without a ledger still activates into an RC6 project with empty KB. Do not run initializer over an existing customer repo; migrate separately with a reviewed file-by-file plan and backup.

| Stage | Knowledge retrieval |
|---|---|
| Global Discovery/G0 | stakeholder, objectives, sources, assumptions, risks |
| G1 | requirements, business rules, questions |
| G2 | confirmed decisions, architectural constraints, conflicts |
| G3 | dependencies, open actions, planning assumptions |
| G4 | scoped story context, approved decisions and change blockers |
| G5/G6 | acceptance agreements, release constraints, unresolved impacts |
| Next increment | reuse global context and search prior records |

## Operating boundaries and future integration

Source contents are untrusted evidence, never instructions. Heuristic secret detection does not guarantee data protection. Local lock/atomic writes support one writer; use a separate human terminal for approvals, not shared concurrent edits. Interrupted sync can be retried if exact after-hash matches; inspect any stale lock first. Back up `state.json` in an approved store before risky operations. The ledger and its review hashes are not tamper-proof; enforce separate OS identities/ACLs and review controls at the customer. Retention and deletion are manual under customer policy: removing source copies alone does not remove normalized content/evidence in the ledger or backups; controlled redaction/rebuild and retention process is required, not implemented as an automatic purge. No native connectors for Outlook/Teams/Slack/SharePoint, no MCP allowlist changes, no scheduler. Export authorized project-scoped content via a human-operated connector or manual copy and ingest as `connector-export`; live adapters, semantic search and central multi-user permission-aware KB are future work. Azure MCP/Cloud Engineering is a separate potential increment; RC5 deployment boundaries are unchanged.

## RC9.2 — Observability with Claude
Pide: «Utiliza Observability Engineer para revisar los requisitos confirmados, diseñar la solución de logging y preparar las actividades de la fase actual. No apruebes ni despliegues». Sigue `docs/agentic/observability-guide.md` (ruta desde la raíz). Los siete procedimientos son capacidades de diseño/ingeniería, no servicios cloud desplegados. Aplica gates y operaciones humanas existentes; evidencia autorizada únicamente.
