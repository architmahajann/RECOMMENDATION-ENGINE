# AWS Deployment Guide

This guide covers deploying the Recommendation Engine to AWS using CloudFormation.

## Prerequisites

- AWS Account with appropriate IAM permissions
- AWS CLI configured with credentials
- Python 3.9+
- Docker and Docker Compose installed locally

## Architecture Overview

The CloudFormation template deploys:

- **VPC with Public/Private Subnets**: Isolated network environment
- **Application Load Balancer (ALB)**: Distributes traffic across instances
- **EC2 Instance**: Runs FastAPI application via Docker
- **RDS PostgreSQL**: Managed database service
- **ElastiCache Redis**: In-memory caching layer
- **S3 Bucket**: Static files and backups
- **CloudFront**: CDN for frontend distribution
- **CloudWatch**: Monitoring and logging

## Step 1: Prepare AWS Environment

### Create Secret for Database Password

```bash
aws secretsmanager create-secret \
  --name recommendation-db-password \
  --description "Database password for recommendation engine" \
  --secret-string '{"password":"YourSecurePassword123!"}'
```

### Create/Update ECR Repository (Optional)

```bash
aws ecr create-repository --repository-name recommendation-engine
docker build -t recommendation-engine:latest .
docker tag recommendation-engine:latest <AWS_ACCOUNT_ID>.dkr.ecr.<REGION>.amazonaws.com/recommendation-engine:latest
docker push <AWS_ACCOUNT_ID>.dkr.ecr.<REGION>.amazonaws.com/recommendation-engine:latest
```

## Step 2: Deploy CloudFormation Stack

### Deploy the Stack

```bash
aws cloudformation create-stack \
  --stack-name recommendation-engine \
  --template-body file://aws-cloudformation.yaml \
  --parameters \
    ParameterKey=EnvironmentName,ParameterValue=production \
    ParameterKey=InstanceType,ParameterValue=t3.medium \
  --capabilities CAPABILITY_IAM \
  --region us-east-1
```

### Monitor Deployment

```bash
aws cloudformation describe-stacks \
  --stack-name recommendation-engine \
  --region us-east-1
```

Or in AWS Console:
1. Navigate to CloudFormation → Stacks
2. Select `recommendation-engine` stack
3. Watch Events tab for progress

## Step 3: Configure EC2 Instance

### SSH into Instance

```bash
ssh -i your-key-pair.pem ec2-user@<EC2_INSTANCE_IP>
```

### Verify Services

```bash
# Check Docker containers
docker ps

# Check application logs
docker logs recommendation-api

# Test API health
curl http://localhost:8000/health
```

## Step 4: Update DNS

1. Get the ALB DNS name:
```bash
aws elbv2 describe-load-balancers \
  --names recommendation-alb \
  --region us-east-1
```

2. Create a Route 53 record pointing to ALB DNS
3. Update frontend to use your domain

## Step 5: Deploy Frontend

### Upload Frontend to S3

```bash
aws s3 sync frontend/ s3://recommendation-engine-<ACCOUNT_ID>/ \
  --region us-east-1
```

### Configure CloudFront

The CloudFront distribution is already created. Access at:
```
https://<CLOUDFRONT_DOMAIN_NAME>
```

## Monitoring and Maintenance

### View CloudWatch Logs

```bash
aws logs tail /aws/ec2/recommendation-api --follow
```

### Scale Instance

```bash
# Update stack with new instance type
aws cloudformation update-stack \
  --stack-name recommendation-engine \
  --template-body file://aws-cloudformation.yaml \
  --parameters \
    ParameterKey=InstanceType,ParameterValue=t3.large \
  --capabilities CAPABILITY_IAM
```

### Create Database Backup

```bash
aws rds create-db-snapshot \
  --db-instance-identifier recommendation-db \
  --db-snapshot-identifier recommendation-db-backup-$(date +%Y%m%d)
```

### View Alarms

```bash
aws cloudwatch describe-alarms \
  --alarm-name-prefix recommendation
```

## Troubleshooting

### Application Not Responding

1. Check EC2 instance status:
```bash
aws ec2 describe-instance-status --instance-ids <INSTANCE_ID>
```

2. SSH into instance and check logs:
```bash
docker logs -f recommendation-api
```

3. Check security group rules allow port 8000

### Database Connection Issues

1. Verify RDS instance status:
```bash
aws rds describe-db-instances \
  --db-instance-identifier recommendation-db
```

2. Test connection from EC2:
```bash
psql -h <RDS_ENDPOINT> -U postgres -d recommendation_engine
```

3. Ensure security group allows PostgreSQL (5432)

### CloudFront Not Serving Content

1. Verify S3 bucket exists and has objects
2. Check CloudFront distribution status in AWS Console
3. Clear cache:
```bash
aws cloudfront create-invalidation \
  --distribution-id <DISTRIBUTION_ID> \
  --paths "/*"
```

## Cost Optimization

1. **Use Reserved Instances** for predictable workloads
2. **Enable S3 Lifecycle Policies** to archive old logs
3. **Set CloudWatch Log Retention** (default: never expire)
4. **Use RDS Read Replicas** for read-heavy workloads
5. **Enable ElastiCache Auto-failover** for redundancy

## Cleanup

To delete all resources:

```bash
aws cloudformation delete-stack \
  --stack-name recommendation-engine \
  --region us-east-1
```

**Warning**: This will delete:
- EC2 instance
- RDS database (with backup)
- ElastiCache cluster
- S3 buckets
- CloudFront distribution
- All associated resources

## Support and Monitoring

### Enable Enhanced Monitoring

```bash
aws rds modify-db-instance \
  --db-instance-identifier recommendation-db \
  --enable-cloudwatch-logs-exports postgresql \
  --apply-immediately
```

### Setup SNS Notifications

```bash
aws sns create-topic --name recommendation-alerts
aws sns subscribe \
  --topic-arn arn:aws:sns:us-east-1:<ACCOUNT_ID>:recommendation-alerts \
  --protocol email \
  --notification-endpoint your-email@example.com
```

## Next Steps

1. Configure SSL/TLS certificate via AWS Certificate Manager
2. Setup Route 53 health checks
3. Configure auto-scaling policies
4. Implement CI/CD pipeline with CodePipeline
5. Enable VPC Flow Logs for security analysis
