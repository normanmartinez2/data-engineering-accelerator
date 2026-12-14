variable "subscription_id" { type = string }
variable "location" { type = string }
variable "resource_group_name" { type = string }
variable "workspace_name" { type = string }
variable "managed_resource_group_name" { type = string }
variable "access_connector_name" { type = string }
variable "storage_account_name" {
  type = string
  validation {
    condition     = can(regex("^[a-z0-9]{3,24}$", var.storage_account_name))
    error_message = "Use a globally unique lowercase storage account name."
  }
}
variable "approved_public_network_access" {
  description = "Explicit lab-only network decision. False requires customer private connectivity and DNS configured separately."
  type = bool
  default = false
}
variable "tags" {
  type = map(string)
  default = { workload = "dea-reference" }
}
