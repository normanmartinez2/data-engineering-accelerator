# Optional knowledge foundation, isolated from the selected processing platform.
# Existing approved resource group, subnet and private DNS zones required.
terraform {
  required_version = ">= 1.10.5, < 2.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.65.0"
    }
  }
}
provider "azurerm" {
  features {}
  subscription_id    = var.subscription_id
  storage_use_azuread = true
}
data "azurerm_client_config" "current" {}
data "azurerm_resource_group" "approved" {
  name = var.resource_group_name
}
locals {
  tags = { workload = "knowledge-foundation", environment = "dev", project = var.project }
}
resource "azurerm_storage_account" "landing" {
  name                            = var.storage_account_name
  resource_group_name             = data.azurerm_resource_group.approved.name
  location                        = data.azurerm_resource_group.approved.location
  account_tier                    = "Standard"
  account_replication_type        = "LRS"
  account_kind                    = "StorageV2"
  is_hns_enabled                  = true
  min_tls_version                 = "TLS1_2"
  https_traffic_only_enabled      = true
  shared_access_key_enabled       = false
  allow_nested_items_to_be_public = false
  public_network_access_enabled   = false
  tags                            = local.tags
  lifecycle { prevent_destroy = true }
}
resource "azurerm_storage_container" "data" {
  for_each              = toset(["landing", "curated"])
  name                  = each.key
  storage_account_id    = azurerm_storage_account.landing.id
  container_access_type = "private"
  lifecycle { prevent_destroy = true }
}
resource "azurerm_search_service" "search" {
  name                          = var.search_service_name
  resource_group_name           = data.azurerm_resource_group.approved.name
  location                      = data.azurerm_resource_group.approved.location
  sku                           = "basic"
  local_authentication_enabled  = false
  public_network_access_enabled = false
  replica_count                 = 1
  partition_count               = 1
  identity { type = "SystemAssigned" }
  tags = local.tags
  lifecycle { prevent_destroy = true }
}
resource "azurerm_key_vault" "reference" {
  name                          = var.key_vault_name
  resource_group_name           = data.azurerm_resource_group.approved.name
  location                      = data.azurerm_resource_group.approved.location
  tenant_id                     = data.azurerm_client_config.current.tenant_id
  sku_name                      = "standard"
  rbac_authorization_enabled    = true
  purge_protection_enabled      = true
  public_network_access_enabled = false
  soft_delete_retention_days    = 90
  tags                          = local.tags
  lifecycle { prevent_destroy = true }
}
locals {
  endpoints = {
    blob   = { id = azurerm_storage_account.landing.id, group = "blob" }
    dfs    = { id = azurerm_storage_account.landing.id, group = "dfs" }
    search = { id = azurerm_search_service.search.id, group = "searchService" }
    vault  = { id = azurerm_key_vault.reference.id, group = "vault" }
  }
}
resource "azurerm_private_endpoint" "data" {
  for_each            = local.endpoints
  name                = "pe-${var.project}-${each.key}-dev"
  location            = data.azurerm_resource_group.approved.location
  resource_group_name = data.azurerm_resource_group.approved.name
  subnet_id           = var.approved_subnet_id
  private_service_connection {
    name                           = "psc-${each.key}"
    private_connection_resource_id = each.value.id
    subresource_names              = [each.value.group]
    is_manual_connection           = false
  }
  private_dns_zone_group {
    name                 = "default"
    private_dns_zone_ids = [var.private_dns_zone_ids[each.key]]
  }
}
# Pre-existing isolated principals approved by security, never human/agent credentials.
resource "azurerm_role_assignment" "landing_writer" {
  scope                = "${azurerm_storage_account.landing.id}/blobServices/default/containers/landing"
  role_definition_name = "Storage Blob Data Contributor"
  principal_id         = var.ingestion_principal_id
}
resource "azurerm_role_assignment" "search_definition" {
  scope                = azurerm_search_service.search.id
  role_definition_name = "Search Service Contributor"
  principal_id         = var.release_principal_id
}
resource "azurerm_role_assignment" "search_documents" {
  scope                = azurerm_search_service.search.id
  role_definition_name = "Search Index Data Contributor"
  principal_id         = var.release_principal_id
}
output "knowledge_dev_binding" {
  value = { search_service = azurerm_search_service.search.name, storage = azurerm_storage_account.landing.name, environment = "dev" }
}
