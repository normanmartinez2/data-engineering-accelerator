# ADR-002: Storage format

Status: Proposed baseline

Decision: Use Parquet with full snapshot overwrite; evaluate Iceberg for atomic updates and concurrent reads.

Consequences: Simpler local demo; not transactional, no CDC.
