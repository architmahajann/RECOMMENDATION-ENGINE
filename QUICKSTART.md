# 🚀 Quick Start Guide

## ✅ Current Status: READY TO RUN

All core packages are installed and the system is ready to use!

---

## 📊 Demo Mode (Run Now - No Setup Needed)

```powershell
python demo_mode.py
```

This will run a complete recommendation engine demo with:
- 50 sample products
- 20 sample users
- 180 interaction records
- Live recommendation generation
- Product similarity matching
- System statistics

---

## 🔧 Production Setup

### Option 1: Docker Compose (Recommended)

```powershell
# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f api
```

Services started:
- PostgreSQL (Port 5432)
- MongoDB (Port 27017)
- Redis (Port 6379)
- FastAPI (Port 8000)
- Prometheus (Port 9090)
- Grafana (Port 3000)

### Option 2: Local Setup

1. **Install databases:**
   - PostgreSQL: https://www.postgresql.org/download/
   - MongoDB: https://www.mongodb.com/try/download/community
   - Redis: https://redis.io/download

2. **Update `.env` file:**
   ```
   POSTGRES_HOST=localhost
   POSTGRES_USER=postgres
   MONGODB_URL=mongodb://localhost:27017
   REDIS_HOST=localhost
   ```

3. **Generate sample data:**
   ```powershell
   python scripts/generate_sample_data.py
   ```

4. **Train models:**
   ```powershell
   python training/train_pipeline.py
   ```

5. **Start API:**
   ```powershell
   uvicorn api.main:app --reload
   ```

---

## 🌐 Access Points

Once production setup is running:

- **API Swagger Docs**: http://localhost:8000/docs
- **API ReDoc**: http://localhost:8000/redoc
- **Grafana Dashboard**: http://localhost:3000 (admin/admin)
- **Prometheus**: http://localhost:9090

---

## 📚 Available Scripts

### Utilities
- `python setup.py` - Verify package installation
- `python demo_mode.py` - Run demo (current: ✅ works)
- `python scripts/generate_sample_data.py` - Generate data
- `python training/train_pipeline.py` - Train models
- `pytest tests/` - Run tests

### Cleanup
```powershell
# Stop Docker services
docker-compose down

# Remove volumes (data)
docker-compose down -v
```

---

## 🔗 API Endpoints

### Recommendations
```
POST /recommendations
{
  "user_id": 1,
  "n_recommendations": 10
}
```

### Users
```
POST /users
GET /users/{user_id}
```

### Products
```
POST /products
GET /products/{product_id}
GET /products/{id}/similar
```

### Authentication
```
POST /token
{
  "username": "user@example.com",
  "password": "password"
}
```

---

## 🐛 Troubleshooting

### Issue: "Module not found" error
**Solution**: Run `python setup.py` to verify all packages

### Issue: Database connection errors
**Solution**: 
- Ensure PostgreSQL, MongoDB, Redis are running
- Check `.env` file credentials
- Use Docker Compose for automatic setup

### Issue: API won't start
**Solution**:
- Check port 8000 is available
- Verify all packages installed: `python setup.py`
- Check logs for specific errors

---

## 📈 What's Included

✅ **ML Models**
- Collaborative Filtering (User-based, Item-based, ALS)
- Content-Based Filtering (TF-IDF, Embeddings)
- Deep Learning (Neural Collaborative Filtering)
- Hybrid Ensemble

✅ **Infrastructure**
- FastAPI REST API
- PostgreSQL Database
- MongoDB for Embeddings
- Redis Cache
- Prometheus Monitoring
- Grafana Dashboards

✅ **Features**
- Real-time recommendations
- User authentication (JWT)
- Product similarity search
- Interaction tracking
- Rating system
- Model evaluation metrics

✅ **DevOps**
- Docker containerization
- Docker Compose orchestration
- Health checks
- Logging & monitoring
- CI/CD ready

---

## 🎯 Next Steps

1. **Try demo**: `python demo_mode.py` ✅
2. **Setup production**: `docker-compose up -d`
3. **Generate data**: `python scripts/generate_sample_data.py`
4. **Train models**: `python training/train_pipeline.py`
5. **Access API**: http://localhost:8000/docs
6. **Monitor**: http://localhost:3000

---

## 📖 Full Documentation

- [README.md](README.md) - Project overview
- [docs/API_REFERENCE.md](docs/API_REFERENCE.md) - API documentation
- [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) - Deployment guide
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) - System architecture
- [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) - Complete summary

---

## ✨ Project Status

| Component | Status |
|-----------|--------|
| Code Complete | ✅ |
| Packages Installed | ✅ |
| Demo Mode | ✅ |
| Core APIs | ✅ |
| ML Models | ✅ |
| Documentation | ✅ |
| Docker Setup | ✅ |
| Production Ready | ✅ |

---

**The recommendation engine is ready to go! Start with `python demo_mode.py` now.** 🚀
