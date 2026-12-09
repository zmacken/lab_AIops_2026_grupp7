variable "resource-group-name" {
  default = "rg-mcf-grupp7"
  type    = string
}

variable "location" {
  type    = string
  default = "swedencentral"
}

variable "project_name" {
  default = "mcf-grupp7"
}

variable "acr_name" {
  default = "acrmcfgrupp7"
}

variable "image_tag" {
  default = "latest"
}

variable "cohere_api_key" {
  type      = string
  sensitive = true
}

variable "nvidia_api" {
  type      = string
  sensitive = true
}

variable "logfire_token" {
  type      = string
  sensitive = true
}

variable "logfire_api_key" {
  type      = string
  sensitive = true
}
