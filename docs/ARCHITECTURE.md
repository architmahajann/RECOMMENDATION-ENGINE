# System Architecture

## Overview

The E-Commerce Recommendation Engine is a production-ready, scalable system designed to provide personalized product recommendations using advanced machine learning techniques.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                          Client Layer                            │
│              (Web App, Mobile App, Third-party APIs)            │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Load Balancer / CDN                         │
│                  (Nginx, AWS ALB, CloudFront)                    │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                        API Gateway                               │
│           (Authentication, Rate Limiting, Caching)               │
└───────────────────────────┬─────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        ▼                   ▼                   ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│   API        │    │   API        │    │   API        │
│  Instance 1  │    │  Instance 2  │    │  Instance N  │
│  (FastAPI)   │    │  (FastAPI)   │    │  (FastAPI)   │
└──────┬───────┘    └──────┬───────┘    └──────┬───────┘
       │                   │                   │
       └───────────────────┼───────────────────┘
                           │
        ┌──────────────────┼──────────────────┐
        ▼                  ▼                  ▼
┌──────────────┐   ┌──────────────┐   ┌──────────────┐
│ Cache Layer  │   │Model Service │   │ Task Queue   │
│   (Redis)    │   │   (Hybrid    │   │   (Celery)   │
│              │   │ Recommender) │   │              │
└──────────────┘   └──────┬───────┘   └──────────────┘
                          │
        ┌─────────────────┼─────────────────┐
        ▼                 ▼                 ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│ PostgreSQL   │  │   MongoDB    │  │  Model       │
│ (User,       │  │ (Embeddings, │  │  Storage     │
│ Product,     │  │  Features)   │  │  (S3/Local)  │
│ Interaction) │  │              │  │              │
└──────────────┘  └──────────────┘  └──────────────┘
```

## Component Details

### 1. Client Layer

**Purpose**: Interface for end users and applications

**Technologies**:
- Web browsers
- Mobile applications (iOS/Android)
- Third-party API consumers

**Capabilities**:
- Product browsing
- Recommendation consumption
- User authentication
- Interaction tracking

### 2. Load Balancer / CDN

**Purpose**: Distribute traffic and cache static content

**Technologies**:
- Nginx
- AWS Application Load Balancer (ALB)
- CloudFront CDN

**Features**:
- SSL/TLS termination
- Geographic distribution
- DDoS protection
- Static asset caching

### 3. API Gateway

**Purpose**: Single entry point for all API requests

**Responsibilities**:
- Request routing
- Authentication/Authorization
- Rate limiting
- Request/response transformation
- Logging and monitoring

**Implementation**: FastAPI middleware

### 4. API Layer

**Technology**: FastAPI with Uvicorn

**Endpoints**:
- `/recommendations` - Get personalized recommendations
- `/products/{id}/similar` - Find similar products
- `/interactions` - Record user interactions
- `/ratings` - Submit product ratings
- `/users` - User management
- `/products` - Product management

**Features**:
- Async request handling
- Auto-generated OpenAPI docs
- Request validation with Pydantic
- JWT authentication
- CORS support

### 5. Hybrid Recommender System

**Architecture**:

```
┌─────────────────────────────────────────────────────────┐
│              Hybrid Recommendation Engine               │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌────────────────────┐  ┌────────────────────┐       │
│  │ Collaborative      │  │ Content-Based      │       │
│  │ Filtering          │  │ Filtering          │       │
│  ├────────────────────┤  ├────────────────────┤       │
│  │• User-based CF     │  │• TF-IDF            │       │
│  │• Item-based CF     │  │• Word Embeddings   │       │
│  │• Matrix            │  │• Sentence          │       │
│  │  Factorization     │  │  Transformers      │       │
│  │  (ALS)             │  │                    │       │
│  └────────┬───────────┘  └────────┬───────────┘       │
│           │                       │                    │
│           └───────────┬───────────┘                    │
│                       │                                │
│           ┌───────────▼───────────┐                    │
│           │  Deep Learning        │                    │
│           │  (NCF Model)          │                    │
│           ├───────────────────────┤                    │
│           │• Neural CF            │                    │
│           │• Embedding Layers     │                    │
│           │• MLP Layers           │                    │
│           └───────────┬───────────┘                    │
│                       │                                │
│           ┌───────────▼───────────┐                    │
│           │  Weighted Ensemble    │                    │
│           │  (0.3 + 0.3 + 0.4)    │                    │
│           └───────────────────────┘                    │
└─────────────────────────────────────────────────────────┘
```

**Model Details**:

1. **Collaborative Filtering (30% weight)**
   - User-based: Cosine similarity between users
   - Item-based: Cosine similarity between items
   - Matrix Factorization: ALS algorithm with 128 factors

2. **Content-Based (30% weight)**
   - TF-IDF vectorization of product descriptions
   - Sentence embeddings using all-MiniLM-L6-v2
   - Category and brand affinity

3. **Deep Learning (40% weight)**
   - Neural Collaborative Filtering (NCF)
   - Embedding dimension: 128
   - Architecture: GMF + MLP fusion
   - Training: Adam optimizer, Binary crossentropy loss

### 6. Data Layer

#### PostgreSQL (Relational Data)

**Tables**:
- `users` - User profiles and demographics
- `products` - Product catalog
- `interactions` - User-product interactions
- `ratings` - Product ratings and reviews
- `purchases` - Purchase history
- `product_features` - Extracted features
- `model_metrics` - Model performance tracking

**Indexes**:
- User/product IDs
- Timestamps
- Categories and brands
- Composite indexes for joins

#### MongoDB (Document Store)

**Collections**:
- `product_embeddings` - Pre-computed product vectors
- `user_embeddings` - User preference vectors
- `model_artifacts` - Serialized model components

**Use Cases**:
- Fast vector similarity search
- Flexible schema for embeddings
- Horizontal scalability

#### Redis (Cache & Queue)

**Data Structures**:
- Strings: Cached recommendations
- Hashes: User profiles
- Sets: Product categories
- Sorted Sets: Trending products
- Lists: Task queues

**TTL Strategy**:
- Recommendations: 1 hour
- User profiles: 30 minutes
- Product features: 2 hours

### 7. Background Processing

**Technology**: Celery with Redis broker

**Tasks**:
- Model retraining (daily/weekly)
- Batch recommendation generation
- Feature extraction for new products
- Metric calculation and reporting
- Data cleanup and archiving

**Scheduling**:
- Celery Beat for periodic tasks
- Priority queues for urgent tasks

### 8. Monitoring & Observability

**Metrics Collection**: Prometheus

**Metrics**:
- Request rate (requests/sec)
- Response time (p50, p95, p99)
- Error rate
- Cache hit rate
- Model inference time
- Database query time
- Queue length

**Visualization**: Grafana

**Dashboards**:
- API Performance
- Model Metrics
- Infrastructure Health
- User Behavior

**Logging**: Structured logging with Loguru

**Log Levels**:
- DEBUG: Detailed troubleshooting
- INFO: General information
- WARNING: Potential issues
- ERROR: Error conditions
- CRITICAL: System failures

## Data Flow

### Recommendation Request Flow

```
1. User requests recommendations
   │
   ▼
2. API validates request & checks cache
   │
   ├─ Cache Hit → Return cached result
   │
   └─ Cache Miss
      │
      ▼
3. Load user interaction history from PostgreSQL
   │
   ▼
4. Load user/product embeddings from MongoDB
   │
   ▼
5. Hybrid Recommender generates predictions
   │
   ├─ Collaborative Filtering (score_cf)
   ├─ Content-Based Filtering (score_cb)
   └─ Deep Learning (score_dl)
   │
   ▼
6. Combine scores: final = 0.3*cf + 0.3*cb + 0.4*dl
   │
   ▼
7. Rank and filter results
   │
   ▼
8. Fetch product details from PostgreSQL
   │
   ▼
9. Cache results in Redis (TTL: 1 hour)
   │
   ▼
10. Return response to user
```

### Training Pipeline Flow

```
1. Scheduled trigger (daily/weekly)
   │
   ▼
2. Extract data from PostgreSQL
   │
   ▼
3. Preprocess and clean data
   │
   ├─ Filter inactive users/products
   ├─ Apply time decay
   └─ Calculate interaction weights
   │
   ▼
4. Feature engineering
   │
   ├─ User features (demographics, preferences)
   ├─ Product features (TF-IDF, embeddings)
   └─ Interaction features (temporal, contextual)
   │
   ▼
5. Train models in parallel
   │
   ├─ Collaborative Filtering
   ├─ Content-Based
   └─ Deep Learning
   │
   ▼
6. Evaluate on test set
   │
   ├─ Precision@K
   ├─ Recall@K
   ├─ NDCG@K
   └─ MAP
   │
   ▼
7. Save models to disk/S3
   │
   ▼
8. Update model version
   │
   ▼
9. Clear cache
   │
   ▼
10. Log metrics to database
```

## Scalability Strategy

### Horizontal Scaling

- **API Layer**: Add more FastAPI instances behind load balancer
- **Database**: Read replicas for PostgreSQL
- **Cache**: Redis Cluster with sharding
- **Workers**: Scale Celery workers based on queue length

### Vertical Scaling

- Increase CPU/memory for compute-intensive tasks
- Use GPU for deep learning training
- Optimize database queries and indexes

### Caching Strategy

**Level 1**: Application cache (Redis)
- Hot recommendations
- User profiles
- Product features

**Level 2**: CDN
- Static assets
- API responses for anonymous users

**Level 3**: Browser cache
- Client-side caching headers

## Security Architecture

### Authentication & Authorization

- JWT tokens with RS256 algorithm
- Token expiration: 30 minutes
- Refresh token: 7 days
- Role-based access control (RBAC)

### Network Security

- HTTPS/TLS 1.3 only
- VPC isolation for databases
- Security groups/firewall rules
- Private subnets for backend services

### Data Security

- Encrypted data at rest (AES-256)
- Encrypted data in transit (TLS)
- PII anonymization
- Regular security audits

### API Security

- Rate limiting (100 req/min)
- Request size limits
- SQL injection protection (ORM)
- XSS protection
- CORS configuration

## Disaster Recovery

### Backup Strategy

- **Database**: Daily automated backups (7-day retention)
- **Models**: Version-controlled in S3
- **Configuration**: Git repository

### Recovery Procedures

1. Database failure: Switch to read replica
2. Cache failure: Degrade gracefully, skip cache
3. Model service failure: Use fallback model
4. Complete failure: Restore from latest backup

### High Availability

- Multi-AZ deployment
- Auto-scaling groups
- Health checks and auto-recovery
- Failover strategies

## Performance Optimization

### Database Optimization

- Connection pooling (10-20 connections)
- Query optimization with EXPLAIN
- Proper indexing strategy
- Materialized views for aggregations

### Model Optimization

- Pre-compute embeddings
- Batch predictions
- Model quantization
- GPU acceleration for training

### API Optimization

- Async request handling
- Response compression (gzip)
- Pagination for large results
- ETags for caching

## Technology Stack Summary

| Layer | Technology | Purpose |
|-------|-----------|---------|
| API | FastAPI, Uvicorn | REST API server |
| ML Framework | TensorFlow, scikit-learn, implicit | Model training |
| NLP | Sentence Transformers, NLTK, spacy | Text processing |
| Database | PostgreSQL | Relational data |
| Document Store | MongoDB | Embeddings, flexible data |
| Cache | Redis | Fast data access |
| Task Queue | Celery | Background jobs |
| Container | Docker | Application packaging |
| Orchestration | Kubernetes / ECS | Container management |
| Monitoring | Prometheus, Grafana | Metrics and dashboards |
| Load Balancer | Nginx / AWS ALB | Traffic distribution |
| Cloud | AWS / GCP / Azure | Infrastructure |

---

This architecture is designed for:
- **Scalability**: Handle millions of users and products
- **Reliability**: 99.9% uptime SLA
- **Performance**: <100ms p95 latency for recommendations
- **Flexibility**: Easy to add new models or features
- **Maintainability**: Clear separation of concerns
