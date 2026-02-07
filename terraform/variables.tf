variable "project_id" {
  type        = string
  description = "GCP Project ID"
}

variable "region" {
  type        = string
  default     = "us-central1"
  description = "GCP region for resources"
}

variable "alert_email" {
  type        = string
  description = "Email address for monitoring alerts"
}

variable "create_test_instance" {
  type        = bool
  default     = false
  description = "Whether to create a test compute instance"
}

variable "machine_type" {
  type        = string
  default     = "e2-micro"
  description = "Machine type for optional test instance"
}

variable "environment" {
  type        = string
  default     = "production"
  description = "Environment name"
}

variable "docker_image" {
  type        = string
  description = "Docker image for Cloud Run service"
  default     = "gcr.io/your-project/recommendation-engine:latest"
}

variable "min_instances" {
  type        = number
  default     = 1
  description = "Minimum number of Cloud Run instances"
}

variable "max_instances" {
  type        = number
  default     = 100
  description = "Maximum number of Cloud Run instances"
}

variable "memory" {
  type        = string
  default     = "512Mi"
  description = "Memory allocation for Cloud Run service"
}

variable "cpu" {
  type        = string
  default     = "1"
  description = "CPU allocation for Cloud Run service"
}
