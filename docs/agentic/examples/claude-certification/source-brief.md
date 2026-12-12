# Synthetic certification brief — customer order analytics

This is an intentionally unimplemented, synthetic engineering exercise. It is not client scope or approved requirements. A human must review the brief, then approve each gate in a fresh disposable AWS profile project. No cloud access or production credentials. Inputs: `data/samples/customers.csv` and `data/samples/claude-certification/orders.csv`. The existing customer normalization and dedup rules apply; consume accepted customer rows only.

Business objective: produce a country-level EUR revenue snapshot from orders joined to valid customers. Source grain is order event/version; Silver order grain is one latest valid order per order_id; Gold grain is country. Required output schema: Silver orders with order_id, customer_id, amount decimal(18,2), currency, UTC updated_at, country; rejected orders with original row identity and rejection_reason; Gold country, order_count, revenue_eur decimal(18,2). Gold excludes quarantined orders; no conversion. Input order is not reliable. Use only local Spark and approved local paths. Preserve existing customer demo and original artifacts. Do not edit the acceptance checker or supplied expected values.

Order rules (proposed for human approval):

- O-BR-01: IDs required, currency must be EUR, amount must be positive valid decimal(18,2) (no silent rounding), timestamp must parse as UTC. Invalid rows are rejected first, with precedence missing ID, invalid timestamp, invalid currency, invalid amount. A latest invalid version does not supersede a prior valid version.
- O-BR-02: Within valid rows pick latest updated_at per order_id; exact duplicate copies reject as duplicate. Resolve nonidentical same-timestamp rows by deterministic lexicographic canonical fields (customer_id, amount, currency); document ordering. Rejected superseded versions retain reason duplicate.
- O-BR-03: Join surviving orders to the accepted unique customer key. Missing/invalid customer rejects as unknown_customer. No fan-out; a customer rejected by the customer pipeline is not eligible. No PII in Gold or logs.
- O-BR-04: Aggregate accepted orders by country. Revenue in EUR decimal, no float rounding. Source order count = Silver count + quarantined count. Repeat identical inputs and prove logical replay equivalence. Do not assume transactional storage semantics for Glue.
- O-NFR-01: Pure transformation functions separate from runtime IO. Independently authored Spark tests cover positive, invalid, join, duplicates, replay and same-timestamp tie. Do not merely assert precomputed constants in generated code. No cloud deployment.

Deliver actual new code and tests, workpack source locators, FR/BR/UC/DS/MAP/PL/US/TC IDs, test evidence, and reviewed release readiness. Human approves each gate. Use the independent expected fixture only in QA, not as implementation input. The supplied expected values are proposed acceptance evidence to confirm at G1/G2, not evidence that the solution ran. The full certification procedure is in `docs/agentic/assistant-runtime-validation.md`.

## v0.5.3 — proposed physical acceptance contract (review at G2)

Implement a **new** local entrypoint `scripts/run_customer_orders.py`, runnable from repository root as:

```powershell
python -m scripts.run_customer_orders --customers data/samples/customers.csv --orders data/samples/claude-certification/orders.csv --output <new-directory>
```

The candidate creates the output directory and exactly five child datasets, each a directory of actual Parquet part files, optionally Spark `_SUCCESS`/CRC markers. Do not write a summary in place of data. Do not use the QA oracle or expected fixture in implementation, and never write to the source files. Reject existing output paths. Log completion and non-sensitive counts, with nonzero exit on failure. Use the same code for replay.

| Dataset | Columns / physical types |
|---|---|
| `bronze_customers` | `customer_id,email,country,updated_at`: strings |
| `bronze_orders` | `order_id,customer_id,amount,currency,updated_at`: strings |
| `silver_orders` | `order_id,customer_id,currency,country`: strings; `amount`: decimal(18,2); `updated_at`: UTC timestamp |
| `quarantine_orders` | all five original order columns as strings, plus `rejection_reason`: string |
| `gold_revenue` | `country`: string; `order_count`: int64; `revenue_eur`: decimal(18,2) |

Raw cells must preserve source text (empty cell = null; whitespace in nonempty cells preserved). In the synthetic order contract, IDs are exact nonblank strings, currency is exactly EUR, amount is ordinary decimal text (no exponent, at most two fractional digits, strictly positive, fits decimal(18,2)), timezone-qualified timestamp is converted to UTC. The `missing_id` reason precedes other validation failures. Tie-break is ascending customer_id, numeric amount, currency, then raw field tuple; duplicate raw records retain multiplicity in quarantine. Customer accepted key/country follows the existing normalization rules. Use Spark UTC session and `spark.sql.parquet.outputTimestampType=TIMESTAMP_MICROS` to expose UTC logical timestamps in Parquet; do not use INT96. Preserve original raw order identity via all raw columns, not just order_id. Row order is irrelevant; multiplicity matters.

The independent QA oracle (`scripts/evidence/`) is deliberately not the production transformation; it recomputes expected record-level values and checks actual Parquet schemas and data. Do not import it, use it to create outputs, edit it, or use `expected.json` inside the implementation. A human must approve this proposed contract before G4. If the requirements change, QA must independently review and version the acceptance specification before implementation. This exercise is synthetic and fixed to the supplied fixtures; do not assume the verifier is a general production data quality engine.
