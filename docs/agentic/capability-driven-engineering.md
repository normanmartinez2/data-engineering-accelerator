# Capability-Driven Engineering — v0.7.0

## RC9.1 — Trabajar conversando con Claude

El flujo principal es lenguaje natural. Abre la misma raíz de la instancia y explica tu objetivo; Claude consulta el estado, elige agentes/skills y ejecuta los scripts permitidos mediante el runner del proyecto. Los bloques CLI son referencias técnicas, salvo los pasos señalados como humanos (aprobación, activación, sincronización, registro, actualización, publicación y DEV autorizado). No los memorices ni los ejecutes rutinariamente. Consulta [Conversational Playbook](conversational-playbook.md). Si el guard bloquea una acción, no lo eludas.

**Ejemplo de prompt:** «Identifica qué capacidades necesita el incremento y cuáles están realmente verificadas».


## Scope and boundaries
The factory is neutral; Claude Code is the only supported assistant. Select the cloud, platform and delivery mode. All four cloud profiles supply reference assets in v0.9; cloud runtime validation remains pending. The new executable **local** reference is available in all projects; no new cloud pipeline is deployed. The catalogue distinguishes local code coverage from runtime certification. `reference` never means deployed or production-ready. No CDC, source-native watermark extraction, streaming, distributed state store or cloud scheduling generator is supplied.

## Delivery modes
`--delivery-mode lightweight` combines meetings into Scope (G0/G1), Design and Plan (G2/G3), Delivery and Release (G4/G5/G6). All seven gate decisions must still be recorded independently in order. Use concise scoped artifacts rather than expansive narratives, no omitted required fields. `standard` is the established workpack and gates. `enterprise` requires HLD, LLD and security-review narratives at G2 onward, and operations-readiness at G6, in addition to the existing validators. Presence is a structural check, not content approval. Use `python -m scripts.delivery_mode` or `python -m scripts.delivery_mode --gate G2`; the normal `validate_agentic --gate` includes enterprise checks for the active workpack. The selected mode is recorded in `config/delivery-mode.yaml` and included in context plans; the assistant cannot modify it directly. For pre-v0.7 customer repos, reconcile via Git and create this config explicitly after human approval; never regenerate over a customer directory.

## Capability-driven workflow
1. G0/G1: identify sources, grain, key, change semantics, ordering, security, service levels, acceptance. Decide if the source emits immutable sequential extracts. Register the normal requirements, business rules and use cases.
2. G2: record required capabilities in `docs/project/capabilities.yaml`. Review `python -m scripts.capabilities --requirements docs/project/capabilities.yaml`. Draft an executable manifest in `pipelines/` only for approved scope. `pipelines/examples/retail-incremental.yaml` is synthetic; it is **not** a customer specification. Link manifest and operator IDs to PL/DS/MAP/BR in the approved design. The manifest compiler validates identifiers, unique fields, source types, dependencies, cycles, and compatible dimension/fact joins. It derives requirements from operators and resolves them against the profile's catalogue.
3. G3: use the deterministic topological order to create stories, dependencies and independent test cases. Assess gaps and agree runtime adaptations. There is no automatic cloud IaC or Lakeflow DAG generation; plan is executable locally through an allowlisted operator registry.
4. G4/G5: run actual batches and inspect physical state. Test initial load, no change, change, late events, duplicate keys, missing foreign keys, type failures, replay, and restart. For cloud Spark, Delta, Glue, or Fabric, implement and validate the actual approved runtime and its transactional guarantees separately.
5. G6: verify approved runtime, evidence, identities and release readiness. No mode or plan grants deployment permission.

## Manifest contract
`schema_version: 1` with `pipelines` list; each has a safe `id`, `operation`, `depends_on`. Source operators `scd1`, `scd2`, `upsert` add `source`, `key`, `event_time`, ordered `columns` and `column_types` (`string` or `integer`). Upsert may add `lookups` from declared SCD1 dependencies to FK columns. Aggregate needs an SCD2 dimension and upsert fact, join key, grouping column and nonnegative amount in integer minor units. No dynamic Python imports, arbitrary SQL or shell dispatch. Up to 32 nodes. DAG ordering is deterministic, independent of YAML list order except manifest hashing. Unknown operators or missing dependencies fail closed. Plan scope is bounded local. `--target delta` additionally requires transactional tables and Delta MERGE. Profile reference gaps do not stop the generic local lab, but strict planning exits nonzero; an approved design/backlog must resolve gaps before real deployment.

```powershell
python -m scripts.pipeline_plan --manifest pipelines/examples/retail-incremental.yaml --profile azure-databricks --target delta --require-reference
```

## Incremental state contract
A JSON microbatch contains schema_version, positive contiguous sequence and sources mapping. Every source appears (empty lists allowed). Explicit typed values, nonempty string keys, UTC canonical `YYYY-MM-DDTHH:MM:SSZ` event times, no null business fields, max 10,000 rows per source and 8 MiB per batch. A single SQLite transaction applies the entire graph and records the last sequence, canonical input SHA-256, state hash and projections. A gap, mismatching replay, incompatible manifest, late event, conflicting same-key/time event, missing FK or invalid type aborts the transaction and leaves the previous watermark. Exact duplicate events within a batch collapse. Exact old-batch replay returns **latest** committed state and does not roll back history. A changed input under an old sequence fails. New source extract sequencing is a manual contract, not source CDC.

- SCD1: latest attributes overwrite prior values by business key. `last_event` tracks event ordering.
- SCD2: changes expire the old row and insert a new row; half-open intervals `[valid_from, valid_to)`, null end/current flag for current version. Unchanged newer events advance `last_event` without a new history row. Late events reject; no implicit backfills, delete events or history repair.
- Upsert: latest version per fact key, corrections replace amount and fact event time. The example uses event time for the historical join; a production design may need separate business occurrence and change timestamps.
- Gold: recomputed locally from committed facts and the as-of SCD2 dimension, integer cents (single currency in this fixture). SCD1 product lookup ensures current FK existence, not historical category attribution. Missing or overlapping temporal matches abort the batch. No partial quarantine path; the whole invalid batch rolls back. Hashes detect accidental state drift, not adversarial alteration. Local single-writer SQLite and memory materialization are **not** distributed Spark.

## Execute the three-batch example (all selected profiles)
```powershell
python -m scripts.run_incremental --manifest pipelines/examples/retail-incremental.yaml --batch data/samples/incremental/batch-1.json --state data/local/retail.sqlite
python -m scripts.run_incremental --manifest pipelines/examples/retail-incremental.yaml --batch data/samples/incremental/batch-2.json --state data/local/retail.sqlite
python -m scripts.run_incremental --manifest pipelines/examples/retail-incremental.yaml --batch data/samples/incremental/batch-3.json --state data/local/retail.sqlite
# Replay the identical batch
python -m scripts.run_incremental --manifest pipelines/examples/retail-incremental.yaml --batch data/samples/incremental/batch-3.json --state data/local/retail.sqlite
python -m scripts.inspect_incremental --state data/local/retail.sqlite --include-rows
```
The synthetic case has Customers C1 ES -> FR, C2 UY, Products P1 Books -> Education, O1 €12.50, O2 €20.00, O3 €7.50 corrected to €10.00. Gold after batch 3: ES 1 order/1250 cents, FR 1/1000, UY 1/2000; total 4250 cents. SCD2 3 versions for 2 customers; SCD1 1 product; 3 facts. Check actual output rather than declaring these expected values as observed. Do not print real customer rows without authorization.

## Databricks Delta lab
In a selected Azure Databricks project, install supported Spark 3.5.4, Java 17 and Delta 3.2.1 using profile setup. Human/QA runs `python -m scripts.run_incremental_delta --destination C:\dev\retail-delta-incremental` (new path). The lab executes three batches and replays each, projects typed rows into local Delta tables and uses `DeltaTable.merge` for changed rows. Keys: business key for SCD1/upsert; `(business key, valid_from)` for SCD2; grouping key for Gold. Matched changes use null-safe comparisons, unmatched keys insert. Gold is an authoritative complete projection for this dedicated lab, so unmatched old groups are removed; never apply that deletion rule to a partial microbatch. The lab reads pinned versions and compares full rows; a no-op replay must not increment versions. Local Delta commit is **per table**, not across the graph. The SQLite commit and Delta publication are not one transaction. If a partial publication fails, no success receipt is emitted; investigate and use a new isolated lab path. A production design must implement per-table publication checkpoints, fencing/locking, independently controlled data validation, incremental compute and recovery. No Unity Catalog, Lakeflow, Delta cloud execution or job conversion is claimed; the v0.6 snapshot Job remains separate. MERGE API reference: https://docs.delta.io/delta-update/ and https://learn.microsoft.com/en-us/azure/databricks/delta/merge .

## Claude Code prompt
Use the active profile and delivery mode. At the current approved gate, compile the manifest, identify capability gaps and link each node to approved rules/contracts. Propose the state and failure/replay semantics. Use existing skills and stop for review. Only implement the authorized story. Execute tests; report actual physical state and runtime logs. Never treat a local SQLite pass as cloud certification. Do not change protected tests, fixtures, gate ledger or security policy.
