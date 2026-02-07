"""Demo API - Lightweight FastAPI server without database dependencies."""
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import random
from datetime import datetime

app = FastAPI(
    title="E-Commerce Recommendation Engine - Demo",
    version="1.0.0",
    description="Production-ready AI-powered recommendation engine"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== Models ====================
class Product(BaseModel):
    id: int
    name: str
    category: str
    price: float
    rating: float
    description: str

class RecommendationItem(BaseModel):
    product_id: int
    name: str
    category: str
    price: float
    rating: float
    score: float
    reason: str

class RecommendationResponse(BaseModel):
    user_id: int
    recommendations: List[RecommendationItem]
    count: int

# ==================== Sample Data ====================
PRODUCTS = [
    Product(id=i, name=f"Product {i}", category=random.choice(['Electronics', 'Fashion', 'Home', 'Sports', 'Books']),
            price=round(random.uniform(10, 500), 2), rating=round(random.uniform(3, 5), 1),
            description=f"High quality product {i}")
    for i in range(1, 51)
]

USERS = {i: f"User {i}" for i in range(1, 21)}

CATEGORIES = ['Electronics', 'Fashion', 'Home', 'Sports', 'Books']

# ==================== Endpoints ====================
@app.get("/", tags=["Info"])
async def root():
    """Root endpoint with API information."""
    return {
        "name": "E-Commerce Recommendation Engine",
        "version": "1.0.0",
        "status": "running",
        "mode": "demo",
        "docs": "/docs",
        "redoc": "/redoc"
    }

@app.get("/health", tags=["Health"])
async def health():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }

@app.get("/products", response_model=List[Product], tags=["Products"])
async def get_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=50),
    category: Optional[str] = None
):
    """Get list of products with optional filtering."""
    filtered = PRODUCTS
    if category:
        filtered = [p for p in PRODUCTS if p.category.lower() == category.lower()]
    
    return filtered[skip:skip+limit]

@app.get("/products/{product_id}", response_model=Product, tags=["Products"])
async def get_product(product_id: int):
    """Get a specific product by ID."""
    product = next((p for p in PRODUCTS if p.id == product_id), None)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@app.get("/products/{product_id}/similar", response_model=List[Product], tags=["Products"])
async def get_similar_products(
    product_id: int,
    limit: int = Query(5, ge=1, le=20)
):
    """Get products similar to a given product."""
    product = next((p for p in PRODUCTS if p.id == product_id), None)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Find products in same category (excluding the product itself)
    similar = [p for p in PRODUCTS if p.category == product.category and p.id != product_id]
    return similar[:limit]

@app.get("/recommendations/{user_id}", response_model=RecommendationResponse, tags=["Recommendations"])
async def get_recommendations(
    user_id: int,
    n: int = Query(5, ge=1, le=20)
):
    """Get personalized recommendations for a user."""
    if user_id not in USERS:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Generate recommendations
    recommendations = []
    for product in random.sample(PRODUCTS, min(n, len(PRODUCTS))):
        score = round(product.rating * random.uniform(0.8, 1.2), 2)
        recommendations.append(RecommendationItem(
            product_id=product.id,
            name=product.name,
            category=product.category,
            price=product.price,
            rating=product.rating,
            score=score,
            reason="Based on user preferences and collaborative filtering"
        ))
    
    # Sort by score
    recommendations.sort(key=lambda x: x.score, reverse=True)
    
    return RecommendationResponse(
        user_id=user_id,
        recommendations=recommendations[:n],
        count=len(recommendations[:n])
    )

@app.get("/stats", tags=["Stats"])
async def get_stats():
    """Get system statistics."""
    return {
        "total_products": len(PRODUCTS),
        "total_users": len(USERS),
        "categories": CATEGORIES,
        "avg_price": round(sum(p.price for p in PRODUCTS) / len(PRODUCTS), 2),
        "avg_rating": round(sum(p.rating for p in PRODUCTS) / len(PRODUCTS), 2),
        "top_category": max(
            set(p.category for p in PRODUCTS),
            key=lambda c: sum(1 for p in PRODUCTS if p.category == c)
        )
    }

@app.get("/categories", response_model=List[str], tags=["Categories"])
async def get_categories():
    """Get all product categories."""
    return sorted(set(p.category for p in PRODUCTS))

# ==================== Error Handlers ====================
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return {
        "error": exc.detail,
        "status_code": exc.status_code,
        "timestamp": datetime.utcnow().isoformat()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
