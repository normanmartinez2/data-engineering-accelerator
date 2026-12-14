variable "subscription_id" { type = string }
variable "resource_group_name" { type = string }
variable "approved_subnet_id" { type = string }
variable "private_dns_zone_ids" {
  type = map(string)
  validation {
    condition     = alltrue([for k in ["blob", "dfs", "search", "vault"] : contains(keys(var.private_dns_zone_ids), k)])
    error_message = "Provide approved private DNS zone IDs for blob, dfs, search and vault."
  }
}
variable "project" {
  type = string
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{2,30}$", var.project))
    error_message = "Use a lowercase project slug."
  }
}
variable "storage_account_name" {
  type = string
  validation {
    condition     = can(regex("^dea[a-z0-9]{3,18}dev$", var.storage_account_name))
    error_message = "Dedicated DEV storage account name required."
  }
}
variable "search_service_name" {
  type = string
  validation {
    condition     = can(regex("^dea-[a-z0-9-]{2,40}-dev$", var.search_service_name))
    error_message = "Dedicated DEV search service required."
  }
}
variable "key_vault_name" {
  type = string
  validation {
    condition     = can(regex("^dea-[a-z0-9-]{2,16}-dev$", var.key_vault_name))
    error_message = "Dedicated DEV vault required."
  }
}
variable "ingestion_principal_id" { type = string }
variable "release_principal_id" { type = string }
