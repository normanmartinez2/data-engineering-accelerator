# Practical transformation patterns — design recipes, not production-ready modules

Use the selected runtime's supported Spark functions. Match each pattern to approved BR/DS/MAP/TC; examples use synthetic data only.

| Pattern | Implementation choice | Independent verification |
|---|---|---|
| Normalize | `trim`, `upper`, explicit cast with invalid-value policy | null vs empty, invalid dates/decimals, schema |
| Deduplicate | Window by business key and total ordering including immutable tie-break | duplicate event, same timestamp, conflicting tie, replay |
| Join | Define grain and join cardinality; validate uniqueness on dimension side | unmatched keys, fanout, row counts, null keys |
| Incremental batch | Read bounded interval `(last_committed, current_high]`; persist checkpoint only after durable successful output | failure before checkpoint, retry same interval, late arrivals, empty batch |
| SCD1 | deterministic winner per key; update only approved columns; use target transactional MERGE where supported | duplicate batch, same values, missing keys, replay |
| SCD2 | define effective-time order, nonoverlapping validity `[from,to)`, one current row per business key; stage changes and commit atomically | late events, two changes for one key, same timestamp, replay, current uniqueness |
| Quarantine | explicit reason codes; route rejects without logging sensitive payload | clean + rejected = input (or approved dedup accounting), reason counts |

See `../examples/deduplication.py` for a narrow Window function. It assumes upstream null-key checks and unique ordering (or identical duplicates); do not use `dropDuplicates(key)` to choose a business winner. A physical output ordering is not guaranteed. Transactional MERGE and checkpoints need a selected provider adapter; Parquet snapshots alone do not provide ACID upserts. SCD2/incremental are design recipes only, not delivered runtime capabilities. Use `../templates/transformation.py` and `test_transformation.py.txt` for new approved work; use existing `src/datalake/customers.py` for the synthetic reference. Do not import templates into production packaging.
