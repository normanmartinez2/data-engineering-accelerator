# Definition of Ready (per implementation story)
A story is ready only when scoped requirements and applicable business rules are approved; source and target contracts, mapping and pipeline dependencies are defined; authorized synthetic data or source access exists; criteria and tests are traceable; dependencies are resolved or sequenced; owner and allowed paths are identified; security constraints and non-functional requirements are addressed; no blocking gap affects the increment. G3 human approval is required before application or infrastructure changes. No agent can self-approve.

For v0.3 link ready stories to the approved UC and planned tests; ensure mapping and contracts are sufficient, sample/profiling limitations documented, and all actual prerequisites exist. Do not assume profile-derived rules are approved.

For v0.5, profile and runtime must be approved for implementation; `scripts.profile validate` must pass. Starter profiles require explicit implementation stories for missing platform definitions and runtime validation. No fallback or automatic cloud release.
