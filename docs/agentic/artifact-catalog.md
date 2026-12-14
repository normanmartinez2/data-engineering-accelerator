> **RC3 precedence:** gates are increment-scoped. G2 allows separately authorized operator spikes after G0/G1; G3 defines a human-reviewed validation plan and DEV enablement; G4 iterates story → unit tests → authorized DEV → independent QA, then integration/use-case checks. G5 includes UAT if required; G6 is release readiness. Follow `incremental-dev-guide.md` for exact execution/approval contracts. Legacy examples illustrate schemas only.

## RC9.1 — Trabajar conversando con Claude

El flujo principal es lenguaje natural. Abre la misma raíz de la instancia y explica tu objetivo; Claude consulta el estado, elige agentes/skills y ejecuta los scripts permitidos mediante el runner del proyecto. Los bloques CLI son referencias técnicas, salvo los pasos señalados como humanos (aprobación, activación, sincronización, registro, actualización, publicación y DEV autorizado). No los memorices ni los ejecutes rutinariamente. Consulta [Conversational Playbook](conversational-playbook.md). Si el guard bloquea una acción, no lo eludas.

**Ejemplo de prompt:** «Identifica qué artefactos debe producir esta etapa y dónde se guardan».


# Artifact catalog — v0.2

All active artifacts are YAML lists under `docs/project/increments/<INC-ID>/` (one key named after the file). Markdown templates are supporting narratives, never a second authoritative catalog. Empty arrays are intentional until discovery. Use stable IDs; references are ID strings except source_refs. YAML examples in `examples/` are synthetic. For each file:

## sources.yaml
Required keys: `id, path, version, access, owner`.

DOC-NNN; path and version identify the immutable input, access=authorized/restricted/unavailable. Each source reference is {source_id: DOC-001, locator: "page 3, section 2"}. Never include secrets.

## gaps.yaml
Required keys: `id, severity, status, description, owner, affected, source_refs`.

GAP-NNN; severity=blocking/high/non-blocking/future; status=open/resolved/accepted-risk. affected is a list of IDs or stage names; source_refs may be empty for absence-of-evidence gaps. Blocking gaps must be resolved (not merely accepted-risk) before advancing.

## requirements.yaml
Required keys: `id, kind, status, description, owner, source_refs, acceptance`.

FR-NNN or NFR-NNN; kind=functional/non-functional; status=draft/approved/rejected; acceptance is a list of measurable criteria. Approved requirements require authorized source references; an approved derived requirement can reference a registered decision record.

## rules.yaml
Required keys: `id, status, description, requirement_refs, source_refs, behavior`.

BR-NNN; status=draft/approved/rejected; behavior is an object describing transformation, conditions, null handling, precedence and examples (record TBD as a gap). requirement_refs are FR/NFR IDs.

## datasets.yaml
Required keys: `id, status, layer, name, owner, classification, requirement_refs, schema, contract_ref`.

DS-NNN; status=draft/approved/rejected; layer=source/bronze/silver/gold/quarantine; schema is a list of {name, type, nullable}; contract_ref is a repository-relative path or locator within this file (e.g. datasets.yaml#DS-001). Include ingestion frequency, key, format, retention and classification as additional fields; do not guess.

## mappings.yaml
Required keys: `id, status, source_dataset, target_dataset, rule_refs, fields`.

MAP-NNN; status=draft/approved/rejected; source_dataset and target_dataset are DS IDs; fields list objects {source, target, transform, rule_refs}; use source=null only for derived fields with an explicit expression. Multi-source joins must be documented with grain, keys and cardinality (separate mapping per input).

## pipelines.yaml
Required keys: `id, status, requirement_refs, dataset_refs, mapping_refs, stages`.

PL-NNN; status=draft/approved/rejected; stages is a list of {id, dataset_ref, depends_on} with stage-local IDs. Include trigger, execution semantics, retry, observability and reconciliation as additional fields.

## stories.yaml
Required keys: `id, epic, status, description, owner_role, requirement_refs, rule_refs, mapping_refs, pipeline_refs, test_refs, depends_on, allowed_paths, acceptance`.

US-NNN; status=draft/ready/in-progress/done/blocked; epic=EPIC-NNN; owner_role is a configured agent name; *_refs and depends_on are ID lists; allowed_paths are repository-relative paths/globs; acceptance is a list of testable criteria.

## test-cases.yaml
Required keys: `id, status, level, requirement_refs, rule_refs, input, expected`.

TC-NNN; status=planned/retired; level=unit/integration/e2e/data-quality/security/operational; input and expected describe synthetic inputs and measurable expected results. Actual execution belongs in evidence.yaml.

## evidence.yaml
Required keys: `id, story_ref, test_ref, result, command, executed_at, artifact_ref`.

EV-NNN; story_ref and test_ref resolve to US/TC; result=passed/failed/skipped; command, executed_at (ISO 8601), artifact_ref describe actual runs; if skipped, record the reason instead of a pass. Evidence must be manually inspected.

## gates.yaml
Required keys: `id, status, reviewer, decision_at, evidence_ref, scope`.

G0…G6; status=approved/rejected; reviewer must be actual authorized human, decision_at ISO 8601, evidence_ref link/locator, scope explicitly identifies the approved increment. Keep at most one current record per gate; archive superseded decisions and reset affected gates on material changes. No fabricated approval.

## Source-to-code trace
DOC locator → FR/NFR → BR → DS/MAP/PL → US → TC → EV → human gate. Reference US/TC IDs in commits and PRs; capture actual commit SHA, CI run, and deployment evidence when applicable. The validator checks selected structural relationships, not business meaning, authorization, security or execution. Human reviews determine validity.

## use-cases.yaml (v0.3)
Required keys: `id, name, description, status, business_objective, business_owner, requirement_refs, rule_refs, dataset_refs, pipeline_refs, depends_on, acceptance`.
Root key `use-cases`; IDs UC-NNN; status=draft/approved/rejected. New workpacks start empty. G1 requires approved scoped cases covering all approved FR/NFR; approved cases need approved FR/BR, nonempty criteria, real human `approved_by` and timezone-aware ISO `approved_at`. The script cannot authenticate approvals. DS/PL references may be empty until G2; at G2 link approved designs and planned tests via `use_case_refs`. At G3 link ready stories; G4 requires linked planned tests included in ready stories and original latest passing evidence. Optional `use_case_refs` on FR/NFR, BR, DS, MAP, PL, US, TC, EV must resolve. No automated approval. Legacy packs without the file retain v0.2 checks (CLI warns); initialize only after human-approved migration. `docs/agentic/examples/synthetic-uc001/` is draft only.

Optional profiling and performance reports under `docs/project/increments/<INC-ID>/profiling/` and `docs/project/increments/<INC-ID>/performance/` record methodology, scope, observed facts vs hypotheses and unresolved gaps. No raw records or sensitive aggregates without authorization. These are engineering evidence, not automatically gate criteria.

## v0.4 technology selection
`config/project-profile.yaml` is the versioned active-profile selector (`schema_version: 1`, `profile`). `profiles/core.yaml` describes common skills/roles and workflow locations. `profiles/<id>/profile.yaml` describes technology capabilities, status and skill routing. These are engineering configuration, not workpack records or approvals. Record the approved decision and ADR locator in workpack `status.md` and G2 design; do not store credentials. The existing workpack YAML schemas and G0–G6 gate ledger remain compatible.
