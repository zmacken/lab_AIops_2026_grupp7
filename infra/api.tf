resource "azurerm_container_app_environment" "env" {
  name                = "${var.project_name}-cae"
  resource_group_name = azurerm_resource_group.rg.name
  location            = azurerm_resource_group.rg.location
}

locals {
  api_secrets = {
    "cohere-api-key"  = { env = "COHERE_API_KEY", value = var.cohere_api_key }
    "nvidia-api"      = { env = "NVIDIA_API", value = var.nvidia_api }
    "logfire-token"   = { env = "LOGFIRE_TOKEN", value = var.logfire_token }
    "logfire-api-key" = { env = "LOGFIRE_API_KEY", value = var.logfire_api_key }
  }
}

resource "azurerm_container_app" "api" {
  name                         = "${var.project_name}-api"
  resource_group_name          = azurerm_resource_group.rg.name
  container_app_environment_id = azurerm_container_app_environment.env.id
  revision_mode                = "Single"

  dynamic "secret" {
    for_each = local.api_secrets
    content {
      name  = secret.key
      value = secret.value.value
    }
  }

  template {
    container {
      name   = "api"
      image  = "mcr.microsoft.com/k8se/quickstart:latest"
      cpu    = 1.0
      memory = "2Gi"

      dynamic "env" {
        for_each = local.api_secrets
        content {
          name        = env.value.env
          secret_name = env.key
        }
      }
    }
  }

  ingress {
    external_enabled = true
    target_port      = 8000
    traffic_weight {
      percentage      = 100
      latest_revision = true
    }
  }

  lifecycle {
    ignore_changes = [template[0].container[0].image]
  }
}
