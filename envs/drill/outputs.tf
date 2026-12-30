output "resource_groups" {
  value = [for region in module.region : region.resource_group_name]
}
