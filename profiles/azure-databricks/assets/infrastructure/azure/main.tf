terraform {
  required_version = ">= 1.10.5, < 2.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }
  }
}
provider "azurerm" {
  features {}
  subscription_id     = var.subscription_id
  storage_use_azuread = true
}
resource "azurerm_resource_group" "reference" {
  name     = var.resource_group_name
  location = var.location
  tags     = var.tags
}
resource "azurerm_storage_account" "lake" {
  name                            = var.storage_account_name
  resource_group_name             = azurerm_resource_group.reference.name
  location                        = azurerm_resource_group.reference.location
  account_tier                    = "Standard"
  account_replication_type        = "LRS"
  is_hns_enabled                  = true
  min_tls_version                 = "TLS1_2"
  shared_access_key_enabled       = false
  allow_nested_items_to_be_public = false
  public_network_access_enabled   = var.approved_public_network_access
  tags                            = var.tags
  lifecycle { prevent_destroy = true }
}
resource "azurerm_storage_container" "data" {
  for_each              = toset(["managed", "landing"])
  name                  = each.key
  storage_account_id    = azurerm_storage_account.lake.id
  container_access_type = "private"
  lifecycle { prevent_destroy = true }
}
resource "azurerm_databricks_workspace" "reference" {
  name                = var.workspace_name
  resource_group_name = azurerm_resource_group.reference.name
  location            = azurerm_resource_group.reference.location
  sku                 = "premium"
  public_network_access_enabled = var.approved_public_network_access
  managed_resource_group_name = var.managed_resource_group_name
  tags                = var.tags
  lifecycle { prevent_destroy = true }
}
resource "azurerm_databricks_access_connector" "uc" {
  name                = var.access_connector_name
  resource_group_name = azurerm_resource_group.reference.name
  location            = azurerm_resource_group.reference.location
  identity { type = "SystemAssigned" }
  tags = var.tags
}
resource "azurerm_role_assignment" "data" {
  for_each             = azurerm_storage_container.data
  scope                = "${azurerm_storage_account.lake.id}/blobServices/default/containers/${each.value.name}"
  role_definition_name = "Storage Blob Data Contributor"
  principal_id         = azurerm_databricks_access_connector.uc.identity[0].principal_id
}
output "workspace_host" { value = "https://${azurerm_databricks_workspace.reference.workspace_url}" }
output "workspace_resource_id" { value = azurerm_databricks_workspace.reference.id }
output "access_connector_id" { value = azurerm_databricks_access_connector.uc.id }
output "managed_url" { value = "abfss://managed@${azurerm_storage_account.lake.name}.dfs.core.windows.net/" }
output "landing_url" { value = "abfss://landing@${azurerm_storage_account.lake.name}.dfs.core.windows.net/" }
