# GCP Deployment Guide

This guide covers deploying the Recommendation Engine to Google Cloud Platform using Terraform.

## Prerequisites

- GCP Account with billing enabled
- `gcloud` CLI installed and authenticated
- Terraform >= 1.0 installed
- Docker and Docker Compose installed locally
- Service account key (JSON file)

## Architecture Overview

The Terraform configuration deploys:

- **VPC with Subnet**: Isolated network environment
- **Cloud Run**: Fully managed compute platform for FastAPI
- **Cloud SQL**: Managed PostgreSQL database
- **Memorystore**: Managed Redis cache
- **Cloud Storage**: Buckets for frontend and Terraform state
- **Cloud Load Balancer**: Distributes traffic across regions
- **Cloud Monitoring**: Integrated monitoring and alerts

## Step 1: Prepare GCP Environment

### Set Project Variables

```bash
export PROJECT_ID="your-project-id"
export REGION="us-central1"
export ALERT_EMAIL="your-email@example.com"
```

### Create GCS Bucket for Terraform State

```bash
gsutil mb gs://${PROJECT_ID}-terraform-state
gsutil versioning set on gs://${PROJECT_ID}-terraform-state
```

### Enable Required APIs

```bash
gcloud services enable \
  cloudrun.googleapis.com \
  sqladmin.googleapis.com \
  redis.googleapis.com \
  storage-component.googleapis.com \
  compute.googleapis.com \
  monitoring.googleapis.com \
  logging.googleapis.com \
  secretmanager.googleapis.com
```

### Create Service Account

```bash
gcloud iam service-accounts create recommendation-api \
  --display-name="Recommendation API Service Account"

gcloud projects add-iam-policy-binding ${PROJECT_ID} \
  --member=serviceAccount:recommendation-api@${PROJECT_ID}.iam.gserviceaccount.com \
  --role=roles/cloudsql.client

gcloud projects add-iam-policy-binding ${PROJECT_ID} \
  --member=serviceAccount:recommendation-api@${PROJECT_ID}.iam.gserviceaccount.com \
  --role=roles/secretmanager.secretAccessor
```

### Build and Push Docker Image

```bash
# Configure Docker authentication
gcloud auth configure-docker

# Build Docker image
docker build -t gcr.io/${PROJECT_ID}/recommendation-engine:latest .

# Push to Container Registry
docker push gcr.io/${PROJECT_ID}/recommendation-engine:latest

# Verify image
gcloud container images list --project=${PROJECT_ID}
```

## Step 2: Initialize Terraform

### Create Terraform Files

```bash
# Navigate to terraform directory
cd terraform

# Create backend configuration
cat > backend.tf <<EOF
terraform {
  backend "gcs" {
    bucket = "${PROJECT_ID}-terraform-state"
    prefix = "recommendation-engine"
  }
}
EOF

# Create terraform.tfvars
cat > terraform.tfvars <<EOF
project_id   = "${PROJECT_ID}"
region       = "${REGION}"
alert_email  = "${ALERT_EMAIL}"
docker_image = "gcr.io/${PROJECT_ID}/recommendation-engine:latest"
EOF
```

### Initialize Terraform

```bash
terraform init
```

## Step 3: Plan and Deploy

### Validate Configuration

```bash
terraform validate
terraform fmt -recursive .
```

### Plan Deployment

```bash
terraform plan -out=tfplan
```

### Apply Configuration

```bash
terraform apply tfplan
```

This will create:
- VPC with 1 subnet
- Cloud SQL PostgreSQL instance
- Memorystore Redis cluster
- Cloud Run service
- Load Balancer
- Cloud Storage buckets
- Service accounts and IAM bindings

## Step 4: Verify Deployment

### Get Outputs

```bash
terraform output
```

### Test Cloud Run Service

```bash
# Get the Cloud Run service URL
SERVICE_URL=$(terraform output -raw cloud_run_service_url)

# Test health endpoint
curl ${SERVICE_URL}/health

# Test API
curl -X POST ${SERVICE_URL}/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=sam@example.com&password=pass12345"
```

### Access Cloud SQL from Cloud Shell

```bash
gcloud sql connect recommendation-db \
  --user=postgres \
  --database=recommendation_engine
```

### Check Redis Connection

```bash
# From Cloud Shell, connect to Compute Engine instance
gcloud compute ssh recommendation-test-vm --zone us-central1-a

# Inside instance, test Redis
redis-cli -h <REDIS_HOST> -p 6379 ping
```

## Step 5: Deploy Frontend

### Upload Frontend to Cloud Storage

```bash
gsutil -m cp -r frontend/* gs://${PROJECT_ID}-recommendation-frontend/
```

### Enable Static Website Hosting

```bash
gsutil web set -m index.html gs://${PROJECT_ID}-recommendation-frontend/
```

### Update Frontend Configuration

Edit `frontend/index.html` and update:
```javascript
const API_BASE = 'https://<LOAD_BALANCER_IP>';
```

## Step 6: Setup Custom Domain

### Create DNS Records

1. Get the Load Balancer IP:
```bash
terraform output load_balancer_ip
```

2. In your DNS provider, create an A record:
```
recommendation-engine.yourdomain.com → <LOAD_BALANCER_IP>
```

3. Update Cloud Run traffic mapping to use your domain

## Monitoring and Management

### View Logs

```bash
# Cloud Run logs
gcloud run logs read recommendation-api --limit 50

# Cloud SQL logs
gcloud sql instances describe recommendation-db --format='value(ipAddresses[0].ipAddress)'

# Cloud Monitoring metrics
gcloud monitoring time-series list \
  --filter 'resource.type="cloud_run_revision"'
```

### Create Alerts

```bash
gcloud alpha monitoring policies create \
  --notification-channels=<CHANNEL_ID> \
  --display-name="High CPU Usage" \
  --condition-threshold-value=0.8 \
  --condition-threshold-duration=300s
```

### Scale Cloud Run

```bash
terraform apply -var='max_instances=200'
```

### Create Database Backup

```bash
gcloud sql backups create \
  --instance=recommendation-db \
  --description="Manual backup $(date +%Y%m%d)"
```

## Terraform State Management

### Lock State (Optional)

```bash
gcloud compute backend-services update recommendation-backend \
  --global \
  --enable-circuit-breaker
```

### Remote State Operations

```bash
# List all resources
terraform state list

# Show specific resource
terraform state show 'google_cloud_run_service.api'

# Remove resource from state (DANGEROUS)
terraform state rm 'google_compute_instance.test_instance[0]'
```

## Troubleshooting

### Cloud Run Service Not Starting

```bash
gcloud run services describe recommendation-api --region=${REGION}

# Check logs
gcloud run logs read recommendation-api --limit 100 --region=${REGION}
```

### Database Connection Failed

```bash
# Check Cloud SQL instance status
gcloud sql instances describe recommendation-db

# Test connectivity
gcloud sql connect recommendation-db --user=postgres
```

### Terraform State Lock

```bash
# Force unlock (only if absolutely necessary)
terraform force-unlock <LOCK_ID>
```

### Redis Connection Issues

```bash
# Verify Memorystore instance
gcloud redis instances describe recommendation-redis --region=${REGION}

# Check authorized networks
gcloud redis instances describe recommendation-redis \
  --region=${REGION} \
  --format='value(authorizedNetwork)'
```

## Cost Optimization

1. **Auto-scaling**: Cloud Run scales to zero when no requests
2. **Committed Use Discounts**: Purchase CUDs for Cloud SQL and Memorystore
3. **Regional Resources**: Deploy in regions closer to users
4. **Storage Classes**: Use Nearline for infrequent access
5. **Monitoring**: Set budget alerts in GCP Console

## Cleanup

To delete all infrastructure:

```bash
# Destroy all resources
terraform destroy

# Delete Terraform state bucket
gsutil -m rm -r gs://${PROJECT_ID}-terraform-state

# Delete GCS bucket for frontend
gsutil -m rm -r gs://${PROJECT_ID}-recommendation-frontend

# Delete Docker image
gcloud container images delete gcr.io/${PROJECT_ID}/recommendation-engine:latest
```

## CI/CD Integration

### Setup Cloud Build

```bash
# Create cloudbuild.yaml for automated deployments
cat > cloudbuild.yaml <<EOF
steps:
  - name: 'gcr.io/cloud-builders/docker'
    args: ['build', '-t', 'gcr.io/$PROJECT_ID/recommendation-engine:latest', '.']
  - name: 'gcr.io/cloud-builders/docker'
    args: ['push', 'gcr.io/$PROJECT_ID/recommendation-engine:latest']
  - name: 'gcr.io/cloud-builders/gke-deploy'
    args: ['run', '--filename=.']
images:
  - 'gcr.io/$PROJECT_ID/recommendation-engine:latest'
EOF

# Push trigger
gcloud builds submit --region=us-central1
```

## Security Best Practices

1. **Enable Binary Authorization** to enforce image signatures
2. **Use Cloud KMS** for encryption key management
3. **Enable Cloud Audit Logs** for compliance
4. **Implement VPC Service Controls** for network security
5. **Use Workload Identity** instead of service account keys
6. **Enable Cloud Armor** for DDoS protection

## Support

For issues, consult:
- [Cloud Run Documentation](https://cloud.google.com/run/docs)
- [Cloud SQL Documentation](https://cloud.google.com/sql/docs)
- [Terraform GCP Provider](https://registry.terraform.io/providers/hashicorp/google/latest/docs)
