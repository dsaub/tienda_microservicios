variable "project_id" {
  description = "Google Cloud Project ID"
  type        = string
}

variable "region" {
  description = "Google Cloud Region"
  type        = string
  default     = "europe-southwest1"
}

variable "zone" {
  description = "Google Cloud Zone"
  type        = string
  default     = "europe-southwest1-a"
}

variable "ssh_user" {
  description = "Usuario SSH de las máquinas virtuales"
  type        = string
  default     = "ansible"
}

variable "ssh_public_key_path" {
  description = "Ruta a la clave pública SSH"
  type        = string
  default     = "~/.ssh/id_ed25519.pub"
}

variable "microservices" {
  description = "Máquinas virtuales de los microservicios"

  type = map(object({
    machine_type = string
    private_ip   = string
    disk_size    = number
  }))

  default = {}
}