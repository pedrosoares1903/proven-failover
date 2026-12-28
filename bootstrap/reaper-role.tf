# The unattended job gets the smallest role that works. Deleting a resource group deletes everything inside it,
# so no permission over clusters, databases or networks is needed.
resource "azurerm_role_definition" "reaper" {
  name        = "proven-failover-reaper"
  scope       = local.subscription_scope
  description = "List and delete resource groups."

  permissions {
    actions = [
      "Microsoft.Resources/subscriptions/read",
      "Microsoft.Resources/subscriptions/resourceGroups/read",
      "Microsoft.Resources/subscriptions/resourceGroups/delete",
    ]
  }

  assignable_scopes = [local.subscription_scope]
}

resource "azurerm_role_assignment" "reaper" {
  scope              = local.subscription_scope
  role_definition_id = azurerm_role_definition.reaper.role_definition_resource_id
  principal_id       = azuread_service_principal.pipeline["reaper"].object_id
  principal_type     = "ServicePrincipal"
}
