# ADR 008 — Neutral factory and explicit technology selection

Status: Implemented in v0.5 design; customer-specific architecture and release approval remain pending.

Context: v0.4 selected AWS by default and retained AWS application/IaC in the root. This made a generic name insufficient and risked handing Azure clients unrelated resources.

Decision: factory has no active profile. Separate reusable Core from inactive provider packs. Explicit cloud/platform selection through interactive or parameterized initializer; export allowlisted Core + chosen profile to one new customer repository. No overwrite, nested repo, automatic Git operation, data or credentials. Preserve historical source/documents and AWS artifact compatibility. Generic infrastructure role ID replaces legacy AWS label; legacy workpack references require mapping at delegation, not automatic modification. Static routing only. Starter cloud deployment is not implemented and must be designed/validated by approved stories. No external vendor skill installation by default.

Alternatives: in-place activation retains unrelated templates in customer workspace; separate version folders duplicate maintenance and risk integrity; fully automatic vendor provisioning assumes unavailable account/tenant constraints. Rejected for this release. The product and each customer project are independent repositories, not parallel versions. Future expansion adds new packs and tests rather than duplicating methodology.

Consequences: one customer workspace; no other providers' deploy files; common unit tests; per-profile regression and cloud evidence. Need to maintain explicit inventory and validate new provider APIs/IaC/runtimes; no claim of universal cloud support.
