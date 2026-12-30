variable "location" {
  description = "Azure region, such as swedencentral. It is also part of every name."
  type        = string
}

variable "address_space" {
  description = "Address range of the virtual network, a /16. Each region needs its own."
  type        = string
}

variable "expires_at" {
  description = "UTC time when the reaper may delete this region, such as 2026-12-29T22:00:00Z."
  type        = string

  validation {
    condition     = can(regex("^\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}:\\d{2}Z$", var.expires_at))
    error_message = "expires_at must look like 2026-12-29T22:00:00Z. The reaper cannot read anything else."
  }
}
