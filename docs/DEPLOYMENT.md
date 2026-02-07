# Deployment Guide

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Local Development](#local-development)
3. [Docker Deployment](#docker-deployment)
4. [AWS Deployment](#aws-deployment)
5. [Kubernetes Deployment](#kubernetes-deployment)
6. [Monitoring & Logging](#monitoring--logging)
7. [Scaling Strategy](#scaling-strategy)

## Prerequisites

- Docker 20.10+
- Docker Compose 2.0+
- Python 3.10+
- PostgreSQL 15+
- MongoDB 7+
- Redis 7+
- AWS CLI (for AWS deployment)
- kubectl (for Kubernetes deployment)

## Local Development

### 1. Environment Setup

```bash
# Clone repository
git clone <repository-url>
cd "Recommendation engine"

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

```bash
# Copy environment file
cp .env.example .env

# Edit configuration
nano .env
```

Required environment variables:
```env
# Database
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=recommendation_engine
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_secure_password

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379

# MongoDB
MONGODB_URL=mongodb://localhost:27017

# Security
SECRET_KEY=your-secret-key-change-in-production
```

### 3. Database Setup

```bash
# Start databases
docker-compose up -d postgres mongodb redis

# Generate sample data
python scripts/generate_sample_data.py

# Verify connection
python -c "from database.connection import test_connections; test_connections()"
```

### 4. Train Models

```bash
# Train all models
python training/train_pipeline.py

# Models will be saved in models/saved/
```

### 5. Run Application

```bash
# Start API server
uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload

# In separate terminal, start Celery
celery -A tasks.celery_app worker --loglevel=info
```

Visit `http://localhost:8000/docs` for API documentation.

## Docker Deployment

### Single Container

```bash
# Build image
docker build -t recommendation-engine:latest .

# Run container
docker run -d \
  --name recommendation-api \
  -p 8000:8000 \
  -e POSTGRES_HOST=host.docker.internal \
  -e REDIS_HOST=host.docker.internal \
  -e MONGODB_URL=mongodb://host.docker.internal:27017 \
  recommendation-engine:latest
```

### Docker Compose (Full Stack)

```bash
# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f api

# Scale API workers
docker-compose up -d --scale api=4

# Stop all services
docker-compose down
```

Services included:
- PostgreSQL (port 5432)
- MongoDB (port 27017)
- Redis (port 6379)
- API (port 8000)
- Celery Worker
- Prometheus (port 9090)
- Grafana (port 3000)

### Health Checks

```bash
# API health
curl http://localhost:8000/health

# Database health
docker-compose exec postgres pg_isready

# Redis health
docker-compose exec redis redis-cli ping
```

## AWS Deployment

### Architecture

```
Internet → ALB → ECS Fargate → RDS PostgreSQL
                              → DocumentDB (MongoDB)
                              → ElastiCache (Redis)
                              → S3 (Models)
```

### 1. Setup Infrastructure

```bash
# Create VPC and subnets
aws ec2 create-vpc --cidr-block 10.0.0.0/16

# Create RDS PostgreSQL
aws rds create-db-instance \
  --db-instance-identifier recommendation-db \
  --db-instance-class db.t3.medium \
  --engine postgres \
  --engine-version 15.4 \
  --master-username postgres \
  --master-user-password <secure-password> \
  --allocated-storage 100

# Create ElastiCache Redis
aws elasticache create-cache-cluster \
  --cache-cluster-id recommendation-cache \
  --cache-node-type cache.t3.medium \
  --engine redis \
  --num-cache-nodes 1

# Create DocumentDB
aws docdb create-db-cluster \
  --db-cluster-identifier recommendation-docdb \
  --engine docdb \
  --master-username admin \
  --master-user-password <secure-password>
```

### 2. Container Registry

```bash
# Create ECR repository
aws ecr create-repository --repository-name recommendation-engine

# Login to ECR
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin \
  <account-id>.dkr.ecr.us-east-1.amazonaws.com

# Build and push image
docker build -t recommendation-engine:latest .
docker tag recommendation-engine:latest \
  <account-id>.dkr.ecr.us-east-1.amazonaws.com/recommendation-engine:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/recommendation-engine:latest
```

### 3. ECS Deployment

```bash
# Create ECS cluster
aws ecs create-cluster --cluster-name recommendation-cluster

# Create task definition
aws ecs register-task-definition --cli-input-json file://deployment/aws/task-definition.json

# Create service
aws ecs create-service \
  --cluster recommendation-cluster \
  --service-name recommendation-api \
  --task-definition recommendation-task \
  --desired-count 2 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx],securityGroups=[sg-xxx],assignPublicIp=ENABLED}"
```

### 4. Load Balancer

```bash
# Create Application Load Balancer
aws elbv2 create-load-balancer \
  --name recommendation-alb \
  --subnets subnet-xxx subnet-yyy \
  --security-groups sg-xxx

# Create target group
aws elbv2 create-target-group \
  --name recommendation-targets \
  --protocol HTTP \
  --port 8000 \
  --vpc-id vpc-xxx \
  --target-type ip
```

### 5. Auto Scaling

```bash
# Register scalable target
aws application-autoscaling register-scalable-target \
  --service-namespace ecs \
  --scalable-dimension ecs:service:DesiredCount \
  --resource-id service/recommendation-cluster/recommendation-api \
  --min-capacity 2 \
  --max-capacity 10

# Create scaling policy
aws application-autoscaling put-scaling-policy \
  --service-namespace ecs \
  --scalable-dimension ecs:service:DesiredCount \
  --resource-id service/recommendation-cluster/recommendation-api \
  --policy-name cpu-scaling \
  --policy-type TargetTrackingScaling \
  --target-tracking-scaling-policy-configuration file://deployment/aws/scaling-policy.json
```

## Kubernetes Deployment

### 1. Prepare Kubernetes Manifests

Create `deployment/kubernetes/` with:
- `namespace.yaml`
- `configmap.yaml`
- `secrets.yaml`
- `deployment.yaml`
- `service.yaml`
- `ingress.yaml`
- `hpa.yaml`

### 2. Deploy to Kubernetes

```bash
# Create namespace
kubectl create namespace recommendation-engine

# Apply configurations
kubectl apply -f deployment/kubernetes/

# Check deployment
kubectl get pods -n recommendation-engine
kubectl get svc -n recommendation-engine

# View logs
kubectl logs -f deployment/recommendation-api -n recommendation-engine
```

### 3. Horizontal Pod Autoscaling

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: recommendation-api-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: recommendation-api
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
```

### 4. Ingress Configuration

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: recommendation-ingress
  annotations:
    cert-manager.io/cluster-issuer: letsencrypt-prod
spec:
  ingressClassName: nginx
  rules:
  - host: api.recommendation.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: recommendation-api
            port:
              number: 8000
```

## Monitoring & Logging

### Prometheus Configuration

```yaml
# monitoring/prometheus.yml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'recommendation-api'
    static_configs:
      - targets: ['api:8000']
```

### Grafana Dashboards

1. **API Metrics**
   - Request rate
   - Response time
   - Error rate
   - Active users

2. **Model Performance**
   - Prediction latency
   - Cache hit rate
   - Model accuracy

3. **Infrastructure**
   - CPU usage
   - Memory usage
   - Database connections
   - Queue length

### Logging

```python
# Configure structured logging
import logging
from loguru import logger

logger.add(
    "logs/api.log",
    rotation="100 MB",
    retention="30 days",
    level="INFO",
    format="{time} {level} {message}"
)
```

### CloudWatch Integration (AWS)

```bash
# Install CloudWatch agent
aws ssm send-command \
  --document-name "AWS-ConfigureAWSPackage" \
  --parameters action=Install,name=AmazonCloudWatchAgent

# Configure log groups
aws logs create-log-group --log-group-name /aws/ecs/recommendation-engine
```

## Scaling Strategy

### Vertical Scaling

```bash
# Increase resources
docker-compose up -d --scale api=1 --no-recreate
# Update container resources in docker-compose.yml
```

### Horizontal Scaling

```bash
# Add more API workers
docker-compose up -d --scale api=4

# Kubernetes
kubectl scale deployment recommendation-api --replicas=10
```

### Database Scaling

**PostgreSQL Read Replicas:**
```bash
aws rds create-db-instance-read-replica \
  --db-instance-identifier recommendation-db-replica \
  --source-db-instance-identifier recommendation-db
```

**Redis Clustering:**
```bash
aws elasticache create-replication-group \
  --replication-group-id recommendation-cache-cluster \
  --num-cache-clusters 3
```

### Performance Optimization

1. **Caching Strategy**
   - Level 1: Application cache (Redis)
   - Level 2: CDN for static assets
   - Level 3: Browser caching

2. **Database Optimization**
   - Connection pooling
   - Query optimization
   - Index tuning

3. **Model Serving**
   - Pre-compute embeddings
   - Batch predictions
   - Model compression

## Backup & Recovery

### Database Backups

```bash
# PostgreSQL backup
docker-compose exec postgres pg_dump -U postgres recommendation_engine > backup.sql

# Restore
docker-compose exec -T postgres psql -U postgres recommendation_engine < backup.sql

# Automated backups (AWS RDS)
aws rds modify-db-instance \
  --db-instance-identifier recommendation-db \
  --backup-retention-period 7
```

### Model Backups

```bash
# Backup to S3
aws s3 sync models/saved/ s3://recommendation-models/backups/$(date +%Y%m%d)/

# Restore from S3
aws s3 sync s3://recommendation-models/backups/latest/ models/saved/
```

## Security Checklist

- [ ] Use HTTPS/TLS in production
- [ ] Set strong SECRET_KEY
- [ ] Enable database encryption
- [ ] Use AWS Secrets Manager for sensitive data
- [ ] Implement rate limiting
- [ ] Enable CORS appropriately
- [ ] Regular security updates
- [ ] Monitor access logs
- [ ] Implement WAF rules
- [ ] Use VPC for internal services

## Troubleshooting

### Common Issues

**API not starting:**
```bash
# Check logs
docker-compose logs api

# Verify database connection
docker-compose exec api python -c "from database.connection import test_connections; test_connections()"
```

**High memory usage:**
```bash
# Monitor resources
docker stats

# Reduce batch size in config.py
BATCH_SIZE=128
```

**Slow recommendations:**
```bash
# Check cache
docker-compose exec redis redis-cli INFO stats

# Rebuild indexes
python scripts/rebuild_indexes.py
```

## Next Steps

After deployment:
1. Set up monitoring alerts
2. Configure backup schedules
3. Implement CI/CD pipeline
4. Load test the system
5. Set up staging environment
6. Document runbooks
