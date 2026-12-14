resource "google_compute_instance" "gateway" {
  name         = "microservices-gateway"
  machine_type = "e2-micro"
  zone         = var.zone

  tags = ["gateway", "iap-ssh"]

  can_ip_forward = true

  boot_disk {
    auto_delete = true

    initialize_params {
      image = "debian-cloud/debian-13"
      size  = 10
      type  = "pd-standard"
    }
  }

  network_interface {
    subnetwork = google_compute_subnetwork.main.id
    network_ip = "10.10.0.10"

    access_config {}
  }

  metadata = {
    ssh-keys               = "${var.ssh_user}:${trimspace(file(pathexpand(var.ssh_public_key_path)))}"
    block-project-ssh-keys = "TRUE"
    enable-oslogin         = "FALSE"
  }

  labels = {
    environment = "development"
    role        = "gateway"
  }
}