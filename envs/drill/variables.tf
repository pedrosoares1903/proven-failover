variable "subscription_id" {
  description = "Set by env.sh, never written in the repository."
  type        = string
}

variable "expires_at" {
  description = "Set by env.sh. The reaper deletes everything here after this time."
  type        = string
}
