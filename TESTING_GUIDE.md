# Recommendation Engine - Complete Testing Guide

## ✅ System Status
- **Server**: Running on http://127.0.0.1:8000
- **Swagger UI**: http://127.0.0.1:8000/docs
- **Database**: PostgreSQL (Docker)
- **MongoDB & Redis**: Running via Docker Compose

## 📊 Current Data
- **Users**: 1 (username: sam, email: sam@example.com, password: pass12345)
- **Products**: 3
  - Product 1 (P001): iPhone 15 Pro
  - Product 2 (P002): MacBook Pro
  - Product 3 (P003): AirPods Pro
- **Interactions**: 18 (various types: view, click, cart_add, purchase, wishlist)

## 🔐 Authentication Steps

### 1. Get Access Token
1. Open Swagger UI: http://127.0.0.1:8000/docs
2. Find **POST /token** endpoint
3. Click "Try it out"
4. Enter credentials:
   - **username**: `sam@example.com`
   - **password**: `pass12345`
5. Click "Execute"
6. Copy the `access_token` from the response

### 2. Authorize Swagger UI
1. Click the green "Authorize" button at the top right
2. Enter: `Bearer YOUR_ACCESS_TOKEN` (replace with token from step 1)
3. Click "Authorize"
4. Close the authorization dialog

## 📝 API Endpoints to Test

### Health Check
- **GET /health**
  - No authentication required
  - Returns database stats and model status

### User Management
- **POST /users** - Create a new user
- **GET /users/me** - Get current user info (requires auth)

### Product Management
- **POST /products** - Create a product (requires auth)
- **GET /products/{id}** - Get product by ID
- **GET /products** - List all products
- **GET /products/search?q=iphone** - Search products

### Interactions
- **POST /interactions** - Create an interaction (requires auth)
  ```json
  {
    "product_id": 1,
    "interaction_type": "view",
    "interaction_value": 1.0
  }
  ```
- **GET /interactions/user/{user_id}** - Get user's interactions

### 🎯 Recommendations
- **GET /recommendations/user/{user_id}?top_k=5** - Get recommendations
  - Example: GET /recommendations/user/1?top_k=5
  - Returns personalized product recommendations

## 🧪 Testing Workflow

### Quick Test Sequence
1. **Health Check**: `GET /health` → Verify system is running
2. **Authenticate**: `POST /token` → Get access token
3. **Authorize**: Click "Authorize" button → Enter `Bearer TOKEN`
4. **Get User Info**: `GET /users/me` → Confirm you're logged in as "sam"
5. **List Products**: `GET /products` → See all 3 products
6. **View Interactions**: `GET /interactions/user/1` → See sam's 18 interactions
7. **Get Recommendations**: `GET /recommendations/user/1` → Get AI-powered recommendations

### Create New Interaction
```json
POST /interactions
{
  "product_id": 2,
  "interaction_type": "purchase",
  "interaction_value": 5.0
}
```

### Interaction Types
- `view` → value: 1.0
- `click` → value: 2.0
- `cart_add` → value: 3.0
- `wishlist` → value: 1.5
- `purchase` → value: 5.0

## 🤖 How the Recommendation System Works

The hybrid recommendation engine combines three models:

1. **Collaborative Filtering** (30% weight)
   - Uses user-product interaction patterns
   - Finds similar users and their preferences

2. **Content-Based** (30% weight)
   - Uses product descriptions and features
   - SentenceTransformer embeddings (all-MiniLM-L6-v2)

3. **Deep Learning** (40% weight)
   - Neural network combining both approaches
   - Learns complex user-product relationships

### Training the Model
To retrain the model with updated data:
```powershell
cd "C:\Users\HP\Desktop\OneDrive\Documents\Recommendation engine"
$env:PYTHONPATH="."
.\venv\Scripts\python.exe -c "from training.train_pipeline import TrainingPipeline; TrainingPipeline().run()"
```

## 🛠️ Server Management

### Start Server
```powershell
cd "C:\Users\HP\Desktop\OneDrive\Documents\Recommendation engine"
$env:PYTHONPATH="."
.\venv\Scripts\python.exe -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

### Stop Server
Press `CTRL+C` in the terminal where the server is running

### Restart Server
1. Stop the server (CTRL+C)
2. Run the start command again

## 🐛 Troubleshooting

### Server Won't Start
- Check if port 8000 is already in use
- Ensure Docker containers are running: `docker ps`
- Check database connection in config.py

### No Recommendations Returned
- Verify interactions exist: `GET /interactions/user/1`
- Check if user_id is valid
- Ensure at least 5 interactions per product (MIN_INTERACTIONS setting)

### Authentication Fails
- Verify credentials: sam@example.com / pass12345
- Check token format: `Bearer YOUR_TOKEN`
- Token expires after 30 minutes

## 📁 Project Structure
```
recommendation_engine/
├── api/              # FastAPI endpoints
├── models/           # ML models (collaborative, content-based, deep learning, hybrid)
├── data_preprocessing/ # Data cleaning and feature engineering
├── training/         # Training pipeline
├── database/         # Database models and connections
├── evaluation/       # Model evaluation metrics
├── docs/            # API documentation
└── tests/           # Unit tests
```

## 🎓 Next Steps

1. **Test all endpoints** in Swagger UI
2. **Create more users** to test collaborative filtering
3. **Add more products** to improve recommendations
4. **Create more interactions** to train better models
5. **Retrain the model** with new data
6. **Explore evaluation metrics** to assess model performance

## 📚 Additional Resources
- Swagger API Docs: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- Project Documentation: See `docs/` folder
- Architecture: `docs/ARCHITECTURE.md`
- API Reference: `docs/API_REFERENCE.md`

---
**Status**: ✅ All systems operational
**Last Updated**: 2026-02-01
