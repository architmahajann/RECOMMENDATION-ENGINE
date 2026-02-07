# AI-Powered E-Commerce Recommendation Engine

A production-ready, scalable recommendation engine that uses collaborative filtering, content-based filtering, and deep learning to provide personalized product recommendations.

## 🚀 Features

- **Multiple Recommendation Algorithms**
  - Collaborative Filtering (User-based, Item-based, Matrix Factorization/ALS)
  - Content-Based Filtering with NLP (TF-IDF, Sentence Embeddings)
  - Deep Learning (Neural Collaborative Filtering)
  - Hybrid Model combining all approaches

- **Production-Ready Architecture**
  - RESTful API with FastAPI
  - Redis caching for high performance
  - PostgreSQL for relational data
  - MongoDB for product embeddings
  - Celery for async task processing
  - Docker containerization
  - Prometheus & Grafana monitoring

- **Advanced Features**
  - Real-time recommendations
  - Similar product discovery
  - Personalized explanations
  - Temporal decay for recency
  - Category and brand affinity
  - Comprehensive evaluation metrics

## 📋 Table of Contents

- [Architecture](#architecture)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [API Documentation](#api-documentation)
- [Model Training](#model-training)
- [Deployment](#deployment)
- [Performance](#performance)
- [Contributing](#contributing)

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         API Layer                            │
│                    (FastAPI + Uvicorn)                       │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│                    Hybrid Recommender                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Collaborative│  │Content-Based │  │Deep Learning │     │
│  │  Filtering   │  │  Filtering   │  │    (NCF)     │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│                      Data Layer                              │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │PostgreSQL│  │  MongoDB │  │  Redis   │  │  Celery  │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
```

### Component Overview

1. **API Layer**: FastAPI-based REST API with authentication, caching, and rate limiting
2. **Recommendation Engine**: Hybrid system combining multiple algorithms
3. **Data Layer**: Multi-database architecture for optimal performance
4. **Monitoring**: Prometheus metrics and Grafana dashboards

## 🔧 Installation

### Prerequisites

- Python 3.10+
- Docker & Docker Compose
- PostgreSQL 15+
- MongoDB 7+
- Redis 7+

### Local Development Setup

1. **Clone the repository**
```bash
git clone <repository-url>
cd "Recommendation engine"
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Setup environment variables**
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. **Start databases with Docker**
```bash
docker-compose up -d postgres mongodb redis
```

6. **Initialize database**
```bash
python scripts/generate_sample_data.py
```

## 🚀 Quick Start

### Using Docker Compose (Recommended)

```bash
# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f api
```

The API will be available at `http://localhost:8000`

### Manual Start

```bash
# Start the API server
uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload

# In another terminal, start Celery worker
celery -A tasks.celery_app worker --loglevel=info
```

### Generate Sample Data

```bash
python scripts/generate_sample_data.py
```

This creates:
- 1,000 users
- 5,000 products
- 50,000 interactions
- 10,000 ratings
- 5,000 purchases

## 📚 API Documentation

### Interactive API Docs

Once running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Key Endpoints

#### Authentication

```bash
# Register user
POST /users
{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "secure_password"
}

# Login
POST /token
{
  "username": "john_doe",
  "password": "secure_password"
}
```

#### Get Recommendations

```bash
POST /recommendations
{
  "user_id": 1,
  "num_recommendations": 10,
  "filter_category": "Electronics",
  "exclude_purchased": true,
  "include_explanations": true
}
```

Response:
```json
{
  "user_id": 1,
  "recommendations": [
    {
      "product_id": 123,
      "product_name": "Samsung Galaxy Phone",
      "category": "Electronics",
      "price": 699.99,
      "score": 0.95,
      "explanation": "Based on products you've shown interest in",
      "image_url": "https://..."
    }
  ],
  "model_version": "1.0.0",
  "timestamp": "2026-01-30T10:00:00"
}
```

#### Similar Products

```bash
GET /products/123/similar?top_k=10&method=hybrid
```

#### Record Interaction

```bash
POST /interactions
{
  "user_id": 1,
  "product_id": 123,
  "interaction_type": "view",
  "interaction_value": 1.0
}
```

## 🎓 Model Training

### Train All Models

```bash
python training/train_pipeline.py
```

This will:
1. Load data from database
2. Preprocess and engineer features
3. Train collaborative filtering model
4. Train content-based model
5. Train deep learning model
6. Evaluate performance
7. Save trained models

### Training Configuration

Edit `config.py` to adjust:
- `EMBEDDING_DIM`: Embedding dimensions (default: 128)
- `BATCH_SIZE`: Training batch size (default: 256)
- `EPOCHS`: Number of training epochs (default: 50)
- `LEARNING_RATE`: Learning rate (default: 0.001)

### Model Weights

Adjust hybrid model weights in `config.py`:
- `COLLABORATIVE_WEIGHT`: 0.3
- `CONTENT_WEIGHT`: 0.3
- `DEEP_LEARNING_WEIGHT`: 0.4

## 🚢 Deployment

### Docker Deployment

```bash
# Build and start all services
docker-compose up -d --build

# Scale API workers
docker-compose up -d --scale api=4

# View logs
docker-compose logs -f
```

### AWS Deployment

1. **Setup AWS Resources**
```bash
# Create RDS PostgreSQL instance
# Create DocumentDB (MongoDB-compatible)
# Create ElastiCache Redis cluster
# Create ECS cluster
```

2. **Build and Push Docker Image**
```bash
docker build -t recommendation-engine:latest .
docker tag recommendation-engine:latest <aws-account>.dkr.ecr.us-east-1.amazonaws.com/recommendation-engine:latest
docker push <aws-account>.dkr.ecr.us-east-1.amazonaws.com/recommendation-engine:latest
```

3. **Deploy to ECS**
```bash
aws ecs update-service --cluster recommendation-cluster --service api --force-new-deployment
```

### Kubernetes Deployment

See `deployment/kubernetes/` for manifests:
- Deployment
- Service
- ConfigMap
- Secrets
- HorizontalPodAutoscaler

```bash
kubectl apply -f deployment/kubernetes/
```

## 📊 Performance

### Metrics

The system tracks:
- **Precision@K**: Accuracy of top-K recommendations
- **Recall@K**: Coverage of relevant items
- **NDCG@K**: Normalized discounted cumulative gain
- **MAP**: Mean average precision
- **MRR**: Mean reciprocal rank
- **Hit Rate**: Percentage of successful recommendations

### Optimization

- **Caching**: Redis caching with configurable TTL
- **Database Indexing**: Optimized queries with proper indexes
- **Batch Processing**: Efficient batch prediction
- **Model Serving**: Pre-computed embeddings
- **Async Tasks**: Celery for background jobs

### Monitoring

Access Grafana dashboard at `http://localhost:3000`:
- API request rates
- Cache hit rates
- Model inference times
- Database query performance

## 🔒 Security

- **Authentication**: JWT-based authentication
- **Password Hashing**: BCrypt password hashing
- **CORS**: Configurable CORS middleware
- **Rate Limiting**: API rate limiting (implement with slowapi)
- **Input Validation**: Pydantic schema validation
- **SQL Injection Protection**: SQLAlchemy ORM

## 🧪 Testing

```bash
# Run tests
pytest

# With coverage
pytest --cov=. --cov-report=html
```

## 📈 Scalability

The system is designed to scale:

1. **Horizontal Scaling**: Add more API workers
2. **Database Replication**: PostgreSQL read replicas
3. **Caching**: Multi-level caching strategy
4. **Async Processing**: Celery task queue
5. **Load Balancing**: Nginx/AWS ALB

##  Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 📞 Support

For issues and questions:
- GitHub Issues: [Link to issues]
- Documentation: [Link to docs]
- Email: support@example.com

## Acknowledgments

- TensorFlow/Keras for deep learning
- FastAPI for the web framework
- scikit-learn for ML utilities
- Sentence Transformers for embeddings
- implicit library for collaborative filtering

---

**Built with ❤️ for production e-commerce applications**
#   R E C O M M E N D A T I O N - E N G I N E 
 
 
