# Definition of done
Requirement traced to contract/ADR; code and tests pass; negative cases included; security reviewed; deployment and rollback understood; documentation updated; human acceptance captured. Do not mark cloud deployment complete without cloud evidence.

## v0.2
Use workpack story IDs and test evidence. Check each acceptance criterion, actual test results, data reconciliation, review findings, IaC and deployment validation where applicable. Record skipped tests and approved exceptions. G4/G5 and G6 are separate human decisions.

For transformation stories, validate PySpark/SQL against independent tests and approved contracts, reconciliation and replay where relevant. Include SQL asset bundle consistency and packaging evidence; report unexecuted tests and operational limitations, never mark them passed.

For v0.5 include profile-specific packaging and actual runtime/identity/catalog/rollback checks in addition to shared tests. Structural profile validation is not cloud readiness.
