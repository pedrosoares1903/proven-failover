terraform {
  # This state describes what the pipeline is allowed to do, so it stays out of the pipeline's container.
  # See the limits of this in docs/adr/0003.
  backend "azurerm" {
    resource_group_name  = "rg-tfstate"
    storage_account_name = "sttfstate48qgh2"
    container_name       = "tfstate"
    key                  = "proven-failover-bootstrap.tfstate"
    use_azuread_auth     = true
  }
}
