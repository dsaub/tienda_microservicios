resource "google_compute_network" "main" {
  name                    = "microservices-dev"
  auto_create_subnetworks = false
}

resource "google_compute_subnetwork" "main" {
  name          = "microservices-dev-subnet"
  ip_cidr_range = "10.10.0.0/24"
  region        = var.region
  network       = google_compute_network.main.id
}

resource "google_compute_firewall" "internal" {
  name    = "microservices-allow-internal"
  network = google_compute_network.main.id

  source_ranges = ["10.10.0.0/24"]

  allow {
    protocol = "tcp"
  }

  allow {
    protocol = "udp"
  }

  allow {
    protocol = "icmp"
  }
}

resource "google_compute_firewall" "public" {
  name    = "microservices-allow-http"
  network = google_compute_network.main.id

  source_ranges = ["0.0.0.0/0"]
  target_tags   = ["gateway"]

  allow {
    protocol = "tcp"
    ports    = ["80", "443"]
  }
}

resource "google_compute_firewall" "ssh" {
  name    = "microservices-allow-ssh"
  network = google_compute_network.main.id

  source_ranges = ["35.235.240.0/20"]
  target_tags   = ["iap-ssh"]

  allow {
    protocol = "tcp"
    ports    = ["22"]
  }
}

resource "google_compute_route" "private_internet" {
  name       = "microservices-private-internet"
  network    = google_compute_network.main.id
  dest_range = "0.0.0.0/0"

  next_hop_instance      = google_compute_instance.gateway.self_link
  next_hop_instance_zone = var.zone

  priority = 900
  tags     = ["private"]
}

resource "google_compute_route" "iap_return" {
  name       = "microservices-iap-return"
  network    = google_compute_network.main.id
  dest_range = "35.235.240.0/20"

  next_hop_gateway = "default-internet-gateway"
  priority         = 800
}