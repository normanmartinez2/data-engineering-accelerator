terraform {
  required_version = ">= 1.10, < 2.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.65.0"
    }
  }
}
provider "azurerm" {
  features {}
  subscription_id = var.subscription_id
  storage_use_azuread = true
}
data "azurerm_client_config" "current" {}
locals {
  prefix = "dea-${var.project}-${var.unique_suffix}-${var.environment}"
  storage_name = "dea${replace(var.project, "-", "")}${var.unique_suffix}${var.environment}"
  tags = { project = var.project, environment = var.environment, workload = "synthetic-reference" }
}
resource "azurerm_resource_group" "reference" {
  name = "rg-${local.prefix}"
  location = var.location
  tags = local.tags
}
resource "azurerm_storage_account" "lake" {
  name = local.storage_name
  resource_group_name = azurerm_resource_group.reference.name
  location = azurerm_resource_group.reference.location
  account_tier = "Standard"
  account_replication_type = "LRS"
  account_kind = "StorageV2"
  is_hns_enabled = true
  min_tls_version = "TLS1_2"
  https_traffic_only_enabled = true
  shared_access_key_enabled = false
  allow_nested_items_to_be_public = false
  public_network_access_enabled = false
  tags = local.tags
  lifecycle { prevent_destroy = true }
}
# ARM container API; no public storage bootstrap or key retrieval.
resource "azurerm_storage_container" "lake" {
  for_each = toset(["workspace", "landing", "curated"])
  name = each.key
  storage_account_id = azurerm_storage_account.lake.id
  container_access_type = "private"
  lifecycle { prevent_destroy = true }
}
# The operator subnet and DNS zones are approved landing-zone resources.
resource "azurerm_private_endpoint" "storage" {
  for_each = toset(["dfs", "blob"])
  name = "pe-${local.prefix}-${each.key}"
  location = azurerm_resource_group.reference.location
  resource_group_name = azurerm_resource_group.reference.name
  subnet_id = var.operator_subnet_id
  private_service_connection {
    name = "psc-${each.key}"
    private_connection_resource_id = azurerm_storage_account.lake.id
    subresource_names = [each.key]
    is_manual_connection = false
  }
  private_dns_zone_group {
    name = "default"
    private_dns_zone_ids = [var.private_dns_zone_ids[each.key]]
  }
}
resource "azurerm_synapse_workspace" "reference" {
  name = local.prefix
  resource_group_name = azurerm_resource_group.reference.name
  location = azurerm_resource_group.reference.location
  storage_data_lake_gen2_filesystem_id = "https://${azurerm_storage_account.lake.name}.dfs.core.windows.net/${azurerm_storage_container.lake["workspace"].name}"
  azuread_authentication_only = true
  managed_virtual_network_enabled = true
  public_network_access_enabled = false
  identity { type = "SystemAssigned" }
  tags = local.tags
  lifecycle { prevent_destroy = true }
}
resource "azurerm_synapse_workspace_aad_admin" "reference" {
  synapse_workspace_id = azurerm_synapse_workspace.reference.id
  login = var.admin_group_name
  object_id = var.admin_group_object_id
  tenant_id = data.azurerm_client_config.current.tenant_id
}
resource "azurerm_synapse_workspace_sql_aad_admin" "reference" {
  synapse_workspace_id = azurerm_synapse_workspace.reference.id
  login = var.admin_group_name
  object_id = var.admin_group_object_id
  tenant_id = data.azurerm_client_config.current.tenant_id
}
resource "azurerm_synapse_spark_pool" "reference" {
  name = "deaspark"
  synapse_workspace_id = azurerm_synapse_workspace.reference.id
  node_size_family = "MemoryOptimized"
  node_size = "Medium"
  spark_version = "3.5"
  auto_scale {
    min_node_count = 3
    max_node_count = 5
  }
  auto_pause { delay_in_minutes = 15 }
  tags = local.tags
}
resource "azurerm_private_endpoint" "synapse_dev" {
  name = "pe-${local.prefix}-devapi"
  location = azurerm_resource_group.reference.location
  resource_group_name = azurerm_resource_group.reference.name
  subnet_id = var.operator_subnet_id
  private_service_connection {
    name = "psc-dev"
    private_connection_resource_id = azurerm_synapse_workspace.reference.id
    subresource_names = ["dev"]
    is_manual_connection = false
  }
  private_dns_zone_group {
    name = "default"
    private_dns_zone_ids = [var.private_dns_zone_ids["dev"]]
  }
}
resource "azurerm_synapse_managed_private_endpoint" "storage" {
  for_each = toset(["dfs", "blob"])
  name = "lake-${each.key}"
  synapse_workspace_id = azurerm_synapse_workspace.reference.id
  target_resource_id = azurerm_storage_account.lake.id
  subresource_name = each.key
  depends_on = [azurerm_private_endpoint.synapse_dev]
}
resource "azurerm_role_assignment" "synapse_storage" {
  for_each = { workspace = "Storage Blob Data Contributor", landing = "Storage Blob Data Reader", curated = "Storage Blob Data Contributor" }
  scope = azurerm_storage_container.lake[each.key].id
  role_definition_name = each.value
  principal_id = azurerm_synapse_workspace.reference.identity[0].principal_id
}
resource "azurerm_role_assignment" "landing_operator" {
  scope = azurerm_storage_container.lake["landing"].id
  role_definition_name = "Storage Blob Data Contributor"
  principal_id = var.landing_operator_object_id
}
resource "azurerm_role_assignment" "qa_reader" {
  for_each = toset(["landing", "curated"])
  scope = azurerm_storage_container.lake[each.key].id
  role_definition_name = "Storage Blob Data Reader"
  principal_id = var.qa_group_object_id
}
resource "azurerm_data_factory" "reference" {
  name = local.prefix
  location = azurerm_resource_group.reference.location
  resource_group_name = azurerm_resource_group.reference.name
  managed_virtual_network_enabled = true
  public_network_enabled = false
  identity { type = "SystemAssigned" }
  tags = local.tags
}
resource "azurerm_data_factory_integration_runtime_azure" "reference" {
  name = "deaManagedIR"
  data_factory_id = azurerm_data_factory.reference.id
  location = azurerm_resource_group.reference.location
  virtual_network_enabled = true
}
resource "azurerm_data_factory_managed_private_endpoint" "synapse" {
  name = "synapse-dev"
  data_factory_id = azurerm_data_factory.reference.id
  target_resource_id = azurerm_synapse_workspace.reference.id
  subresource_name = "dev"
  depends_on = [azurerm_data_factory_integration_runtime_azure.reference]
}
# Synapse RBAC grants for ADF identity are a human-operated prerequisite, not Azure ARM RBAC.
output "release_binding" {
  value = {
    account = azurerm_storage_account.lake.name
    target = var.environment
    workspace = azurerm_synapse_workspace.reference.name
    factory = azurerm_data_factory.reference.name
    pool = azurerm_synapse_spark_pool.reference.name
    subscription = var.subscription_id
    resource_group = azurerm_resource_group.reference.name
  }
}
output "adf_principal_id" { value = azurerm_data_factory.reference.identity[0].principal_id }
output "synapse_principal_id" { value = azurerm_synapse_workspace.reference.identity[0].principal_id }
