# ADR-007 — Introduce a common engineering core and explicit technology profiles

Status: implemented local design; pending human architecture review and runtime certification. This ADR records the v0.4 reconstruction decisions; it does not represent a customer approval.

## Context

The accelerator is a complete AWS Glue reference plus a reusable Agentic SDLC. A second platform such as Azure Databricks should not require duplicated requirements, role definitions, business transformations or gates. Prior version-folder migrations caused risk of lost assets; existing paths and historical evidence must be preserved.

## Alternatives

1. Independent repositories per platform: fast initial isolation, but diverging skills, standards and duplicated maintenance.
2. Immediate full physical relocation and universal runtime abstraction: clean separation in theory, but breaks working Terraform/build paths and assumes equivalent cloud semantics.
3. Staged common core, explicit profile descriptors and static local adapter: preserve tested paths and extract the implementation boundary first; later add isolated provider assets. Selected for v0.4.

## Decision and consequences

- One `config/project-profile.yaml`, a core inventory and three descriptors. Only AWS Glue is a reference implementation; Azure descriptors are planned and fail closed for execution. Status is not a gate approval.
- Extract original local metadata/build/demo implementation into `scripts/platforms/aws_glue.py`; legacy commands delegate. Retain the original runtime paths, contracts, Terraform, Glue/Lambda and tests. The original Parquet snapshot is profile-specific I/O.
- Keep eight role IDs and the 27 skills. Infrastructure role retains the legacy `aws-infrastructure` ID to preserve references. Common workflow skills are separated from profile-specific candidates. At v0.4 both assistants read shared instructions; this historical compatibility decision is superseded by ADR 010.
- Future Databricks uses reviewed official skills as pinned dependencies, not automatically installed. Terraform and application bundles have non-overlapping resource owners.
- Local profile validation is structural; runtime and cloud evidence is separate. No change to G0–G6, no automatic approval, no Terraform apply, no deployment and no customer-specific exporter in v0.4.

## Follow-up and rollback

Revalidate AWS runtime, Terraform, notebook and real assistant discovery; then add Azure Databricks as an independently tested profile. Preserve prior release ZIP and use Git-reviewed rollback rather than deleting assets. A future technology change must reopen affected design and release gates.
