resource "google_compute_instance" "microservice" {
  for_each = var.microservices

  name         = "microservices-${each.key}"
  machine_type = each.value.machine_type
  zone         = var.zone

  tags = ["private", "iap-ssh"]

  boot_disk {
    auto_delete = true

    initialize_params {
      image = "debian-cloud/debian-13"
      size  = each.value.disk_size
      type  = "pd-standard"
    }
  }

  network_interface {
    subnetwork = google_compute_subnetwork.main.id
    network_ip = each.value.private_ip
  }

  metadata = {
    ssh-keys               = "${var.ssh_user}:${trimspace(file(pathexpand(var.ssh_public_key_path)))}"
    block-project-ssh-keys = "TRUE"
    enable-oslogin         = "FALSE"
  }

  labels = {
    environment = "development"
    role        = "microservice"
    service     = each.key
  }

  depends_on = [
    google_compute_route.private_internet,
    google_compute_route.iap_return
  ]
}