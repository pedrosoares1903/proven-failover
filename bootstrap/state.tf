# Owned by the az104-labs repository. Here it is only read.
data "azurerm_storage_account" "state" {
  name                = "sttfstate48qgh2"
  resource_group_name = "rg-tfstate"
}

resource "azurerm_storage_container" "state" {
  name                  = "proven-failover"
  storage_account_id    = data.azurerm_storage_account.state.id
  container_access_type = "private"
}

locals {
  state_container_scope = "${data.azurerm_storage_account.state.id}/blobServices/default/containers/${azurerm_storage_container.state.name}"
}
