# Data engineering
Use explicit schemas, UTC timestamps, deterministic ordering, null checks, quarantine, and no hardcoded cloud paths. Separate pure Spark transformations from entrypoints. Document batch semantics, keys, PII and failures. Avoid collect on non-test workloads. Test duplicate and invalid data and repeatability.

Runtime selection is profile-owned. Business functions are portable Spark DataFrame-to-DataFrame operations; validate version, dialect, timestamp semantics, table format and publication/replay behavior for each profile. The v0.3 Parquet snapshot adapter is not a Delta transaction implementation.
