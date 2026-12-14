variable "workspace_host" {
  type = string
  validation {
    condition = can(regex("^https://[a-zA-Z0-9.-]+\\.azuredatabricks\\.net/?$", var.workspace_host))
    error_message = "Use the approved Azure Databricks workspace host."
  }
}
variable "access_connector_id" { type = string }
variable "managed_url" {
  type = string
  validation {
    condition = can(regex("^abfss://managed@[a-z0-9]{3,24}\\.dfs\\.core\\.windows\\.net/$", var.managed_url))
    error_message = "Use the dedicated managed container output from the Azure root."
  }
}
variable "landing_url" {
  type = string
  validation {
    condition = can(regex("^abfss://landing@[a-z0-9]{3,24}\\.dfs\\.core\\.windows\\.net/$", var.landing_url))
    error_message = "Use the dedicated landing container output from the Azure root."
  }
}
variable "catalog_name" {
  type = string
  validation {
    condition = can(regex("^dea_[a-z][a-z0-9_]{2,40}_(dev|uat)$", var.catalog_name))
    error_message = "Reference catalog must be dedicated to dev or uat."
  }
}
variable "runtime_application_id" { type = string }
variable "qa_principal" { type = string }
