data "azuread_client_config" "current" {}

locals {
  repo = "repo:${var.github_owner}@${var.github_owner_id}/${var.github_repo}@${var.github_repo_id}"

  # One identity per job. Each one accepts a single kind of GitHub token.
  identities = {
    plan   = "${local.repo}:pull_request"
    apply  = "${local.repo}:environment:azure"
    reaper = "${local.repo}:ref:refs/heads/main" # runs every hour, with nobody there to approve
  }
}

resource "azuread_application" "pipeline" {
  for_each = local.identities

  display_name = "proven-failover-${each.key}"
  owners       = [data.azuread_client_config.current.object_id]
}

resource "azuread_service_principal" "pipeline" {
  for_each = local.identities

  client_id = azuread_application.pipeline[each.key].client_id
  owners    = [data.azuread_client_config.current.object_id]
}

resource "azuread_application_federated_identity_credential" "github" {
  for_each = local.identities

  application_id = azuread_application.pipeline[each.key].id
  display_name   = "github-${each.key}"
  audiences      = ["api://AzureADTokenExchange"]
  issuer         = "https://token.actions.githubusercontent.com"
  subject        = each.value
}
