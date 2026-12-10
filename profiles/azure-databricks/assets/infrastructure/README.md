# Azure Databricks infrastructure boundary

No Terraform resources or workspace definitions have been provisioned/generated for this starter.

Platform owner: AzureRM and Databricks Terraform for assigned infrastructure. Application owner: Declarative Automation Bundles for assigned workload resources.

Before implementation approve identity, network, storage/capacity, region, account/tenant, encryption, logs, access and separate DEV/UAT/PROD environments. Record ADR, ownership and test evidence. Validate real vendor definitions and resource plan with authorized tooling; never deploy by default.
