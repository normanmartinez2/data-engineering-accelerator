# Microsoft Data & AI Foundation — RC5

## RC9.1 — Trabajar conversando con Claude

El flujo principal es lenguaje natural. Abre la misma raíz de la instancia y explica tu objetivo; Claude consulta el estado, elige agentes/skills y ejecuta los scripts permitidos mediante el runner del proyecto. Los bloques CLI son referencias técnicas, salvo los pasos señalados como humanos (aprobación, activación, sincronización, registro, actualización, publicación y DEV autorizado). No los memorices ni los ejecutes rutinariamente. Consulta [Conversational Playbook](conversational-playbook.md). Si el guard bloquea una acción, no lo eludas.

**Ejemplo de prompt:** «Evalúa si Microsoft Knowledge Foundation encaja con las fuentes y los requisitos de búsqueda, y distingue referencias de recursos reales».


> **RC9 instance mode:** client paths and project CLI examples below are relative to the internal project. Keep the outer Code workspace open; use `python -m scripts.instance run scripts.<module> ...` from Claude (tests: `python -m scripts.instance run pytest ...`). Human-only actions, setup and Git use an independent human terminal; no Git required to bootstrap. External generation and release verification examples are legacy/synthetic standalone routes, not the RC9 default. See [Self-Contained Instance Guide](self-contained-instance-guide.md).

## 1. Start with the problem, not an assumed platform

A hypothetical water technology engagement needs data mapping, secure Microsoft storage, SharePoint and database ingestion, and AI search. This is an example, not a customer's approved scope. Start neutral in the Wizard. Ask for the existing tenant/subscriptions, regions, Microsoft licensing, SharePoint sites and data ownership, database engine/network/CDC options, source volumes, retention, privacy and authorization requirements. Clarify whether the user needs keyword search, semantic or hybrid search, or an AI assistant with citations. Do not force Databricks/Fabric/ADF into a small workload where managed search and simpler ingestion suffice. RC5 supports assessing alternatives; the optional knowledge pack is exported with all Azure profiles, not AWS. Existing platform-specific reference workloads remain intact.

## 2. Proposed architecture, subject to G2

```mermaid
flowchart LR
  SP[SharePoint] --> G[Graph read adapter]
  DB[Approved database change feed] --> I[Ingestion]
  G --> I
  I --> L[Private landing storage]
  L --> P[Text extraction and chunks]
  A[Reviewed identity and ACL mapping] --> P
  P --> S[Azure AI Search index]
  U[Authenticated user] --> Q[Trusted query backend]
  Q --> S
  S --> Q
  Q --> U
```

Keep original content, source identities, checksums, watermarks and permission metadata. An ingestion identity is not end-user permission. The architecture requires a trusted query backend that validates Entra claims and resolves effective users/groups; users must not hold service search keys or supply their own filters. Deny when identity/ACL cannot be determined. Consider native security features based on approved current API versions, not assumptions. Permission changes, group changes and deletions require explicit reindex/removal and access revocation with bounded freshness. Never continue serving a stale authorized index after a known revocation without a fail-closed query check. RC5 only validates a synthetic full replacement snapshot; it does not solve live SharePoint effective ACL, group expansion, guests, sharing links, sensitivity labels or per-query token validation. Search-only is not RAG: LLM orchestration, embeddings provider, citation evaluation and prompt-injection defense are not implemented end to end.

## 3. Early DEV enablement

Use existing approved infrastructure where possible. Optional `infrastructure/knowledge-foundation/` is a separate AzureRM root (DEV only) for ADLS Gen2, Search Basic, Key Vault, private endpoints for DFS/Blob/Search/Vault, RBAC and existing network/DNS prerequisites. It is not a corporate landing zone or automatic Terraform deployment. It does not configure tenant policy, VNet/hub, graph consent, embedding service, runtime hosting, monitoring or disaster recovery. Names ending in dev are a guard, not a security boundary. Confirm actual subscription, resource group, principal IDs and costs. Run offline provider validation before seeking approval:

```powershell
terraform -chdir=infrastructure/knowledge-foundation init -backend=false -input=false
terraform -chdir=infrastructure/knowledge-foundation validate
```

No cloud credentials are required for init/validate but network access for providers is. Actual plan, apply, protected remote state and role assignments are performed by an authorized human outside Claude. Do not create duplicate landing zones. Private runners must resolve private DNS and reach services; hosted PR builds do not need cloud access. Confirm current provider version/schema and product availability; not validated in this delivery.

## 4. First local vertical slice: two sources and permission-aware search

In a selected Azure project with Python 3.11–3.14 (no Java/Spark needed for this small lab):

```powershell
python -m pip install "pytest>=8,<9"
python -m pytest -q tests/unit/test_knowledge_foundation.py
python -m scripts.knowledge_foundation --destination C:\dev\water-knowledge-lab
```

Choose a new directory. This writes a synthetic SharePoint-like text file to `landing/` and an actual SQLite source database to `source.sqlite`, reads two structured changes, extracts/chunks documents, builds the index payload, then reprocesses a permission change and database tombstone. Three initial chunks; two final chunks; database watermark 2→3. Initially group A sees two matching items, group B sees one. After the change group A sees zero and B sees two. The final payload and state are written to `documents.json` and `state.json`, with hash in `report.json`. Replay reproduces exactly the same payload. This is a local keyword reference, not a semantic search benchmark or a cloud run. Inspect records and permissions rather than trusting a green test.

## 5. Source integration patterns

- `scripts/graph_source.py` is a read-only Graph v1.0 adapter. `GraphSource(token, drive, download_host)` receives a token from a separately authorized operator, an approved drive ID and exact tenant `.sharepoint.com` download host. `delta(cursor)` follows bounded same-drive links; `content(item_id)` gets content, handles only an approved download redirect without forwarding Graph Authorization. If provider redirects to another host, fail and assess it. Tokens/cursors are confidential; do not log them. Graph permissions (e.g. selected scopes with explicit site/library grants) require tenant admin and source owner; confirm supported operations before consent. Actual Graph calls, retries/backoff and permission enumeration are not certified. A delta cursor is committed only after all pages, files, ACL review and downstream state commit succeed. Delta may repeat items; normalize last occurrence and handle folder/deletion records. Live durable cursor/checkpoint store, folder expansion, throttling, permission resolution and scheduled orchestration remain project work.
- `read_database(connection, after, limit, dialect='sqlite'|'sqlserver')` reads a fixed parameterized change-feed view using DB-API, a monotonic unique sequence and tombstones. SQLite exercised; SQL Server dialect is a candidate for externally authorized pyodbc connection, not executed. Confirm real source type, DBA-approved read-only account/view, network, unique sequence, consistent snapshot, CDC/delete semantics; no generic database discovery or raw SQL from the user. Protect cursor/credentials. Other engines require adapters.
- `scripts/knowledge_landing.py` provides a content-addressed raw blob PUT adapter with an external Storage token; approved DEV account only, no overwrite via `If-None-Match: *`, path contains hashes rather than source path. A conflict is not proof of replay success; independently verify bytes. Actual ADLS upload and persistent transactional checkpoint integration remain unverified. Keep sensitive content out of Git and logs.
- `apply_changes` requires normalized records with source, id, deleted flag, data bytes, approved ACL principal IDs and file name. It rejects missing/invalid ACL, unsupported data and duplicate change in same normalized batch. State is bounded, in memory; no distributed streaming, durable atomic publication or individual quarantine. Extract UTF-8 txt/md and text from DOCX XML (no images/OCR/tables fidelity). PDF, Excel, scans, attachments and sensitivity labels require reviewed parsers. Chunk overlap fixed by reference, tune after evaluating data. A failed batch must not publish a cursor or obsolete content.

Example integration design for Claude: “Implement one story for a read-only test SharePoint library. Use approved Graph drive scope, handle pagination and tombstones, persist raw bytes and metadata, resolve ACLs using approved identity rules, validate count/hash and replay in DEV. Do not retrieve production content or deploy without operator authorization. Stop if permissions are uncertain.”

## 6. Search and AI engineering

`index_definition` prepares a stable REST API 2024-07-01 index. `index_documents` deterministically emits chunks and ACL metadata; `search_filter` builds a filter from validated principal IDs. `query_body` optionally prepares a hybrid query with vector prefilter; `index_definition(name, dimensions=...)` and `attach_embeddings(docs, embed, dimensions)` prepare HNSW fields and validate embedding lengths, finite values and nonzero vectors. Embedding function must be a reviewed provider supplied by the project; no automatic LLM calls or fake embeddings published. Use approved region/model/retention and measure search relevance and denied-access tests. Vector/hybrid payload logic tested locally, not actual vector runtime. Semantic ranker, RAG, live user authentication and relevance benchmark require client scope, budget and implementation. Security filter only enforces ACL if trusted backend always applies it; the index alone is not end-user security. Never grant untrusted users direct query credentials to bypass filter.

## 7. Build and controlled DEV delivery

A new controlled deployment reference exists in `.github/workflows/knowledge-dev.yml` or `azure-pipelines-knowledge-dev.yml` depending on provider, when delivery strategy is controlled. It only uses synthetic lab content and creates a new dedicated revision-specific DEV index. It does not publish actual SharePoint content, trigger actual ingestion or activate an index alias. See [CI/CD guide](enterprise-cicd-guide.md). To inspect a local release, use a real full Git SHA from your reviewed checkout (the environment below is a PowerShell operator shell):

```powershell
$sha = git rev-parse HEAD
python -m scripts.knowledge_publish prepare --directory C:\dev\water-search-release --revision $sha
python -m scripts.knowledge_publish validate --directory C:\dev\water-search-release --revision $sha
```

The manifest hashes the index, upload and report. Validation recomputes the synthetic payload and refuses tampering. An authorized isolated operator, after Azure identity/DEV resource and approval checks, can use `python -m scripts.knowledge_publish publish --directory <reviewed-directory> --revision <full-sha> --service <approved-dea-name-dev> --confirm-dev`. This is a real write, may incur charges, must not be run by Claude. It uses Azure CLI token for Search, `If-None-Match: *` new index, uploads documents, checks individual status and search visibility/filter. Search indexing can be eventually consistent: on mismatch stop, inspect existing index and query manually rather than overwrite or create duplicates. No alias switch or rollback automation. For actual client index use a separately designed versioning/permission lifecycle, independent QA and publication approval.

## 8. Suggested first increment and acceptance

1. G0/G1: source owners, one authorized SharePoint library and one database view, expected use case and authorized search users. G2: target stack, private networking, identity, data contract, cursor semantics, ACL strategy, acceptance tests. G3: stories for connectivity, raw landing, extraction, index, search validation and delivery. Keep increment IDs from real planning.
2. G4: perform source connection Technical Spike early, then implement/test one document slice in DEV, then add structured feed and update/delete/ACL tests. Use unit tests, mocked API tests, physical data QA and real DEV tests with independent operator. Link each test to a user story and observed receipt. Do not close G4 without the approved required evidence.
3. G5/G6: demonstrate authorized and denied users including revocation, source/landing reconciliation, document deletion, retrieval quality, recovery, monitoring, retention, costs and rollback. Promote only after human acceptance. For real client, require validated identity resolution, deletion/revocation freshness, load/error recovery and tested production access boundary. Synthetic results are not certification.

Official technical sources:
- https://learn.microsoft.com/graph/api/driveitem-delta?view=graph-rest-1.0
- https://learn.microsoft.com/graph/api/driveitem-get-content?view=graph-rest-1.0
- https://learn.microsoft.com/graph/permissions-selected-overview
- https://learn.microsoft.com/azure/search/search-security-trimming-for-azure-search
- https://learn.microsoft.com/rest/api/searchservice/indexes/create-or-update?view=rest-searchservice-2024-07-01
- https://learn.microsoft.com/azure/search/vector-search-how-to-query
