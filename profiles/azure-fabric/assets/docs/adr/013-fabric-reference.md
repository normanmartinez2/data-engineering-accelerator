# ADR 013 — Fabric reference lifecycle

Accepted for synthetic reference implementation, not for customer production.

Use a dedicated non-schema Lakehouse, GUID-based OneLake paths, Fabric Spark notebooks and Data Factory TridentNotebook dependencies. Review and submit REST create-only payloads manually in DEV/UAT. Capacity, workspace and permissions remain external. Standalone notebooks generated from source avoid runtime package installation. The existing Databricks order transformation is copied unchanged to the Fabric pack to preserve prior platform binaries; parity test detects drift. Keep the independent oracle shared. Delta commits are per table; no distributed atomicity or native Fabric incremental scheduling is claimed.
