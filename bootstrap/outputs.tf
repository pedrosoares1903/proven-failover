output "client_id_plan" {
  value = azuread_application.pipeline["plan"].client_id
}

output "client_id_apply" {
  value = azuread_application.pipeline["apply"].client_id
}

output "tenant_id" {
  value = data.azuread_client_config.current.tenant_id
}

output "client_id_reaper" {
  value = azuread_application.pipeline["reaper"].client_id
}
