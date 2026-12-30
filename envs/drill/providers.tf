provider "azurerm" {
  features {}
  subscription_id = var.subscription_id

  # Registering a service is a write, and the plan identity can only read. New services are registered by hand, once.
  resource_provider_registrations = "none"
}
