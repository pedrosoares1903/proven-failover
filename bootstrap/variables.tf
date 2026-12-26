variable "subscription_id" {
  description = "Set by env.sh, never written in the repository."
  type        = string
}

variable "github_repo_id" {
  description = "Numeric ID of the repository. Set by env.sh."
  type        = string
}

variable "github_owner" {
  type    = string
  default = "pedrosoares1903"
}

variable "github_owner_id" {
  type    = string
  default = "329482237"
}

variable "github_repo" {
  type    = string
  default = "proven-failover"
}
