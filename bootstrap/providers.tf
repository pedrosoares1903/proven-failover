provider "azurerm" {
  features {}
  subscription_id = var.subscription_id
}

# Uses the tenant of your az login.
provider "azuread" {}
