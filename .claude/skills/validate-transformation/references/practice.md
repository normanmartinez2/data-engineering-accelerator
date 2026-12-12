# Validation categories

Confirm correctness, schema, DQ, cardinality, aggregates, replay and quarantine. `reconcile_snapshot` assumes one row per valid record plus rejected versions; it is not appropriate for arbitrary joins. `validate_customer_frames` is demo-specific; additional tests assert rule values and winners. Structural validators do not execute tests, authenticate approvals or verify evidence artifacts. Record failed/skipped according to workpack schema; narrative may say blocked/not executed when no test run occurred. Do not invent timestamp or evidence.
