output "gateway_public_ip" {
  description = "IP pública del API Gateway"
  value       = google_compute_instance.gateway.network_interface[0].access_config[0].nat_ip
}

output "gateway_private_ip" {
  description = "IP privada del API Gateway"
  value       = google_compute_instance.gateway.network_interface[0].network_ip
}

output "gateway_ssh_command" {
  description = "Comando SSH mediante IAP"

  value = join(" ", [
    "gcloud compute ssh",
    "${var.ssh_user}@${google_compute_instance.gateway.name}",
    "--project=${var.project_id}",
    "--zone=${var.zone}",
    "--tunnel-through-iap",
    "--ssh-key-file=${trimsuffix(pathexpand(var.ssh_public_key_path), ".pub")}"
  ])
}


output "microservices_ssh_commands" {
  description = "Comandos SSH mediante IAP"

  value = {
    for name, vm in google_compute_instance.microservice :
    name => join(" ", [
      "gcloud compute ssh",
      "${var.ssh_user}@${vm.name}",
      "--project=${var.project_id}",
      "--zone=${vm.zone}",
      "--tunnel-through-iap",
      "--ssh-key-file=${trimsuffix(pathexpand(var.ssh_public_key_path), ".pub")}"
    ])
  }
}

output "ansible_connection" {
  value = {
    project_id = var.project_id
    ssh_user   = var.ssh_user
    ssh_key = trimsuffix(
      pathexpand(var.ssh_public_key_path),
      ".pub"
    )
  }
}

output "ansible_gateway" {
  value = {
    instance_name = google_compute_instance.gateway.name
    private_ip    = google_compute_instance.gateway.network_interface[0].network_ip
    public_ip     = google_compute_instance.gateway.network_interface[0].access_config[0].nat_ip
    zone          = google_compute_instance.gateway.zone
  }
}

output "microservices" {
  description = "Información de los microservicios"

  value = {
    for name, vm in google_compute_instance.microservice :
    name => {
      instance_name = vm.name
      private_ip    = vm.network_interface[0].network_ip
      machine_type  = vm.machine_type
      zone          = vm.zone
    }
  }
}