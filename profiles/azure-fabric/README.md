# Microsoft Fabric — engineering starter

This profile is selectable and can initialize a self-contained repository, route skills, validate its draft metadata, package portable source and execute the shared local synthetic UC-001. It is **not a provisioned or cloud-tested platform**. No live endpoint, compute, credentials, tenant or subscription is supplied.

| Boundary | Technology |
|---|---|
| Storage | OneLake / Delta |
| Compute / platform | Microsoft Fabric |
| Resource ownership | Fabric tenant/capacity/workspace administrators and approved automation |
| Workloads | Fabric item definitions, Git integration and deployment pipelines |

## Architecture and prerequisites

Candidate services: Fabric capacity, Workspaces, OneLake, Lakehouse, Fabric Spark, Fabric Data Factory, Git integration, Deployment pipelines. Approve only the required services. Confirm region, tenant, environment isolation, runtime versions (the sample needs Spark 3.5+), credentials/identity without secrets, networking and access, capacity/compute, logs, storage layout, schema, retention, cost and recovery with the owners.

## Development workflow

1. G0 collect authorized requirements. G1 use common requirements and use-case skills. G2 review the profile, storage and runtime in an ADR. `platform/runtime-plan.yaml` is a draft engineering plan, not a vendor deployment schema.
2. G3 approve stories. G4 implement pure code using common skills, then use profile skills returned by `python -m scripts.profile skills --gate G4` to implement runtime and platform.
3. Run `python -m scripts.profile run validate-metadata`, `python -m scripts.profile run build`, `python -m scripts.profile run run-local` (local Spark only) and mandatory tests. The last command does not test Microsoft Fabric or Delta storage.
4. Runtime template: `notebooks/platform/fabric_customers.ipynb`. It uses the same UC-001 logic. The explicit `execute_approved` guard is not a security perimeter or genuine approval. Do not execute it against cloud until a human authorizes the exact target and the environment has compatible libraries. The demo uses a serialized full snapshot; separate writes are not atomic as a group. Input and output paths must be distinct and nonoverlapping. The Azure examples use public Azure DFS host naming; sovereign cloud variants need a reviewed adapter.
5. Define approved environment bindings and application deployment from `platform/fabric-items-plan.yaml`. No live deployment definitions, resource IDs, cloud credentials, Terraform resources or deployment workflows are generated for this starter. Do not deploy or mark G6 accepted without implementing and validating these in a reviewed story.

Official reference: https://learn.microsoft.com/en-us/fabric/data-engineering/lakehouse-git-deployment-pipelines

Use the Fabric Environment to attach the reviewed Python library; build a wheel using an approved packaging tool and install through the authorized environment. The included `.ipynb` is portable notebook source, not a Fabric workspace item export. It writes Delta files under explicitly approved OneLake Lakehouse Files paths, not registered managed tables. If managed Tables are needed, design registration/publication separately. Fabric Git and deployment pipelines promote item definitions; they do not copy business data automatically.
