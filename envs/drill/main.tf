locals {
  # One line per region. The ranges cannot overlap, because the two networks will be connected in phase 3.
  regions = {
    swedencentral = "10.10.0.0/16"
  }
}

module "region" {
  source   = "../../modules/region"
  for_each = local.regions

  location      = each.key
  address_space = each.value
  expires_at    = var.expires_at
}
