terraform {
  backend "azurerm" {
    resource_group_name  = "rg-tfstate"
    storage_account_name = "sttfstate48qgh2"
    container_name       = "proven-failover"
    key                  = "drill.tfstate"
    use_azuread_auth     = true
  }
}
