terraform {
  required_version = ">= 1.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
    google-beta = {
      source  = "hashicorp/google-beta"
      version = "~> 5.0"
    }
  }

  backend "gcs" {
    bucket = "recommendation-engine-terraform-state"
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

provider "google-beta" {
  project = var.project_id
  region  = var.region
}

# VPC Network
resource "google_compute_network" "vpc" {
  name                    = "recommendation-vpc"
  auto_create_subnetworks = false
}

# Subnet
resource "google_compute_subnetwork" "subnet" {
  name          = "recommendation-subnet"
  ip_cidr_range = "10.0.1.0/24"
  region        = var.region
  network       = google_compute_network.vpc.id
}

# Firewall Rules
resource "google_compute_firewall" "allow_http" {
  name    = "allow-http"
  network = google_compute_network.vpc.name

  allow {
    protocol = "tcp"
    ports    = ["80", "443"]
  }

  source_ranges = ["0.0.0.0/0"]
}

resource "google_compute_firewall" "allow_ssh" {
  name    = "allow-ssh"
  network = google_compute_network.vpc.name

  allow {
    protocol = "tcp"
    ports    = ["22"]
  }

  source_ranges = ["0.0.0.0/0"]
}

resource "google_compute_firewall" "allow_api" {
  name    = "allow-api"
  network = google_compute_network.vpc.name

  allow {
    protocol = "tcp"
    ports    = ["8000"]
  }

  source_ranges = ["0.0.0.0/0"]
}

# Cloud SQL Instance (PostgreSQL)
resource "google_sql_database_instance" "postgres" {
  name             = "recommendation-db"
  database_version = "POSTGRES_15"
  region           = var.region
  deletion_protection = true

  settings {
    tier            = "db-f1-micro"
    availability_type = "REGIONAL"
    backup_configuration {
      enabled                        = true
      start_time                     = "03:00"
      transaction_log_retention_days = 7
      backup_retention_settings {
        retained_backups = 7
        retention_unit   = "COUNT"
      }
    }

    insights_config {
      query_insights_enabled  = true
      query_string_length     = 1024
      record_application_tags = true
    }
  }
}

# Database
resource "google_sql_database" "recommendation_db" {
  name     = "recommendation_engine"
  instance = google_sql_database_instance.postgres.name
}

# Database User
resource "google_sql_user" "postgres_user" {
  name     = "postgres"
  instance = google_sql_database_instance.postgres.name
  password = random_password.db_password.result
}

# Random password for database
resource "random_password" "db_password" {
  length  = 32
  special = true
}

# Secret Manager for database password
resource "google_secret_manager_secret" "db_password_secret" {
  secret_id = "recommendation-db-password"

  replication {
    automatic = true
  }
}

resource "google_secret_manager_secret_version" "db_password_version" {
  secret      = google_secret_manager_secret.db_password_secret.id
  secret_data = random_password.db_password.result
}

# Memorystore Redis Instance
resource "google_redis_instance" "cache" {
  name           = "recommendation-redis"
  memory_size_gb = 1
  tier           = "basic"
  region         = var.region
  
  authorized_network = google_compute_network.vpc.id
  
  redis_version = "7.0"
  display_name  = "Recommendation Engine Redis Cache"
}

# Cloud Run Service
resource "google_cloud_run_service" "api" {
  name     = "recommendation-api"
  location = var.region

  template {
    spec {
      service_account_email = google_service_account.api_sa.email
      
      containers {
        image = "gcr.io/${var.project_id}/recommendation-engine:latest"

        ports {
          container_port = 8000
        }

        env {
          name  = "DATABASE_URL"
          value = "postgresql+psycopg2://postgres:${google_sql_user.postgres_user.password}@${google_sql_database_instance.postgres.private_ip_address}:5432/recommendation_engine"
        }

        env {
          name  = "REDIS_URL"
          value = "redis://${google_redis_instance.cache.host}:${google_redis_instance.cache.port}"
        }

        env {
          name  = "SECRET_KEY"
          value = random_password.secret_key.result
        }

        env {
          name  = "ALGORITHM"
          value = "HS256"
        }

        resources {
          limits = {
            cpu    = "1"
            memory = "512Mi"
          }
        }
      }

      timeout_seconds = 300
    }

    metadata {
      annotations = {
        "autoscaling.knative.dev/maxScale" = "100"
        "autoscaling.knative.dev/minScale" = "1"
      }
    }
  }

  traffic {
    percent         = 100
    latest_revision = true
  }

  depends_on = [
    google_secret_manager_secret_version.db_password_version
  ]
}

# Cloud Run IAM Binding
resource "google_cloud_run_service_iam_member" "public" {
  service  = google_cloud_run_service.api.name
  location = google_cloud_run_service.api.location
  role     = "roles/run.invoker"
  member   = "allUsers"
}

# Load Balancer
resource "google_compute_region_network_endpoint_group" "cloudrun_neg" {
  name                  = "recommendation-neg"
  network_endpoint_type = "SERVERLESS"
  region                = var.region
  cloud_run {
    service = google_cloud_run_service.api.name
  }
}

resource "google_compute_backend_service" "backend" {
  name            = "recommendation-backend"
  protocol        = "HTTP"
  timeout_sec     = 30
  session_affinity = "NONE"

  backend {
    group = google_compute_region_network_endpoint_group.cloudrun_neg.id
  }

  health_checks = [google_compute_health_check.health.id]
}

resource "google_compute_health_check" "health" {
  name = "recommendation-health-check"

  http_health_check {
    port = 8000
    request_path = "/health"
  }

  check_interval_sec  = 30
  timeout_sec         = 5
  healthy_threshold   = 2
  unhealthy_threshold = 3
}

resource "google_compute_url_map" "url_map" {
  name            = "recommendation-url-map"
  default_service = google_compute_backend_service.backend.id
}

resource "google_compute_target_http_proxy" "http_proxy" {
  name    = "recommendation-http-proxy"
  url_map = google_compute_url_map.url_map.id
}

resource "google_compute_global_forwarding_rule" "forwarding_rule" {
  name       = "recommendation-forwarding-rule"
  ip_version = "IPV4"
  
  load_balancing_scheme = "EXTERNAL"
  port_range            = "80"
  target                = google_compute_target_http_proxy.http_proxy.id
}

# Cloud Storage Bucket for frontend and backups
resource "google_storage_bucket" "frontend" {
  name          = "${var.project_id}-recommendation-frontend"
  location      = var.region
  force_destroy = false

  uniform_bucket_level_access = true

  versioning {
    enabled = true
  }

  lifecycle_rule {
    condition {
      num_newer_versions = 7
    }
    action {
      type = "Delete"
    }
  }
}

# Cloud Storage Bucket for Terraform state
resource "google_storage_bucket" "terraform_state" {
  name          = "${var.project_id}-terraform-state"
  location      = "US"
  force_destroy = false

  uniform_bucket_level_access = true

  versioning {
    enabled = true
  }

  lifecycle_rule {
    condition {
      num_newer_versions = 7
    }
    action {
      type = "Delete"
    }
  }
}

# Service Account for Cloud Run
resource "google_service_account" "api_sa" {
  account_id   = "recommendation-api"
  display_name = "Recommendation API Service Account"
}

# Grant permissions to service account
resource "google_project_iam_member" "cloudsql_client" {
  project = var.project_id
  role    = "roles/cloudsql.client"
  member  = "serviceAccount:${google_service_account.api_sa.email}"
}

resource "google_project_iam_member" "secret_accessor" {
  project = var.project_id
  role    = "roles/secretmanager.secretAccessor"
  member  = "serviceAccount:${google_service_account.api_sa.email}"
}

# Random values for secrets
resource "random_password" "secret_key" {
  length  = 32
  special = true
}

# Monitoring Alert Policy
resource "google_monitoring_alert_policy" "cpu_alert" {
  display_name = "High Cloud Run CPU Usage"
  combiner     = "OR"

  conditions {
    display_name = "CPU usage above 80%"

    condition_threshold {
      filter          = "resource.type = \"cloud_run_revision\" AND metric.type = \"run.googleapis.com/request_count\""
      duration        = "300s"
      comparison      = "COMPARISON_GT"
      threshold_value = 0.8
    }
  }

  notification_channels = [google_monitoring_notification_channel.email.id]
}

# Notification Channel for alerts
resource "google_monitoring_notification_channel" "email" {
  display_name = "Alert Email"
  type         = "email"

  labels = {
    email_address = var.alert_email
  }

  enabled = true
}

# Compute Instance for testing (optional)
resource "google_compute_instance" "test_instance" {
  count         = var.create_test_instance ? 1 : 0
  name          = "recommendation-test-vm"
  machine_type  = "e2-micro"
  zone          = data.google_compute_zones.available.names[0]
  can_ip_forward = false

  boot_disk {
    initialize_params {
      image = "debian-cloud/debian-11"
      size  = 20
    }
  }

  network_interface {
    network    = google_compute_network.vpc.id
    subnetwork = google_compute_subnetwork.subnet.id

    access_config {
      # Ephemeral IP
    }
  }

  metadata_startup_script = file("${path.module}/startup.sh")

  tags = ["http-server", "https-server"]

  service_account {
    email  = google_service_account.api_sa.email
    scopes = ["cloud-platform"]
  }
}

# Data source for available zones
data "google_compute_zones" "available" {
  project = var.project_id
  region  = var.region
}

# Outputs
output "load_balancer_ip" {
  value       = google_compute_global_forwarding_rule.forwarding_rule.ip_address
  description = "External IP of the load balancer"
}

output "cloud_run_service_url" {
  value       = google_cloud_run_service.api.status[0].url
  description = "Cloud Run service URL"
}

output "cloud_sql_connection_name" {
  value       = google_sql_database_instance.postgres.connection_name
  description = "Cloud SQL connection name"
}

output "redis_host" {
  value       = google_redis_instance.cache.host
  description = "Redis instance host"
}

output "redis_port" {
  value       = google_redis_instance.cache.port
  description = "Redis instance port"
}

output "storage_bucket_name" {
  value       = google_storage_bucket.frontend.name
  description = "Cloud Storage bucket for frontend"
}

output "service_account_email" {
  value       = google_service_account.api_sa.email
  description = "Service account email"
}
