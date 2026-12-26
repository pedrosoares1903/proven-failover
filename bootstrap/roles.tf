locals {
  subscription_scope = "/subscriptions/${var.subscription_id}"

  roles = {
    plan-read   = { identity = "plan", role = "Reader", scope = local.subscription_scope }
    plan-state  = { identity = "plan", role = "Storage Blob Data Reader", scope = local.state_container_scope }
    apply-write = { identity = "apply", role = "Contributor", scope = local.subscription_scope }
    apply-state = { identity = "apply", role = "Storage Blob Data Contributor", scope = local.state_container_scope }
  }
}

# No identity can grant access to others yet. The phase that needs it will add it, limited to named roles.
resource "azurerm_role_assignment" "pipeline" {
  for_each = local.roles

  scope                = each.value.scope
  role_definition_name = each.value.role
  principal_id         = azuread_service_principal.pipeline[each.value.identity].object_id
  principal_type       = "ServicePrincipal"
}
