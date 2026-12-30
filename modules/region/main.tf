locals {
  # The reaper only looks at the resource group, but the tags on the rest help to find who spends what.
  tags = {
    project    = "proven-failover"
    expires-at = var.expires_at
  }
}

resource "azurerm_resource_group" "this" {
  name     = "rg-pf-${var.location}"
  location = var.location
  tags     = local.tags
}

resource "azurerm_virtual_network" "this" {
  name                = "vnet-pf-${var.location}"
  resource_group_name = azurerm_resource_group.this.name
  location            = azurerm_resource_group.this.location
  address_space       = [var.address_space]
  tags                = local.tags
}

# The cluster nodes. The first /24 of the range: 251 usable addresses, for a cluster of 2 to 4 nodes.
resource "azurerm_subnet" "nodes" {
  name                 = "snet-nodes"
  resource_group_name  = azurerm_resource_group.this.name
  virtual_network_name = azurerm_virtual_network.this.name
  address_prefixes     = [cidrsubnet(var.address_space, 8, 0)]
}
