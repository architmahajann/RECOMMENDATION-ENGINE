"""FastAPI application for recommendation engine."""
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import List, Optional
import logging
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext

from config import settings
from database.connection import get_db, get_redis, init_mongodb_indexes
from database.models import User, Product, Interaction, Rating, Purchase, ABTest, ABTestResult, UserFeedback
from database.schemas import (
    UserCreate, UserResponse, ProductCreate, ProductResponse,
    InteractionCreate, RatingCreate, PurchaseCreate,
    RecommendationRequest, RecommendationResponse, RecommendationItem,
    Token, TokenData, ABTestCreate, ABTestResponse, ABTestResultCreate,
    UserFeedbackCreate, UserFeedbackResponse, FeedbackSummary
)
from api.cache_manager import CacheManager
from models.hybrid_recommender import HybridRecommender
import json

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.API_VERSION,
    description="Production-ready AI-powered recommendation engine",
    lifespan=None
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# Initialize cache manager
cache_manager = CacheManager()

# Initialize hybrid recommender (loaded from saved models)
try:
    hybrid_recommender = HybridRecommender()
except Exception as e:
    logger.warning(f"Could not initialize hybrid recommender: {e}")
    hybrid_recommender = None


# Disabled to prevent Windows lifespan issues
# @app.on_event("startup")
# async def startup_event():
#     """Initialize services on startup."""
#     pass


# @app.on_event("shutdown")
# async def shutdown_event():
#     """Cleanup on shutdown."""
#     pass


# Authentication utilities
def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash."""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash password."""
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create JWT access token."""
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    
    return encoded_jwt


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """Get current authenticated user."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except JWTError:
        raise credentials_exception
    
    user = db.query(User).filter(User.username == token_data.username).first()
    if user is None:
        raise credentials_exception
    
    return user


# API Endpoints

@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": settings.APP_NAME,
        "version": settings.API_VERSION,
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "models_loaded": bool(hybrid_recommender and getattr(hybrid_recommender, "is_trained", False))
    }


@app.post("/token", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """Authenticate user and return access token."""
    user = db.query(User).filter(User.username == form_data.username).first()
    
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(
        data={"sub": user.username, "user_id": user.id}
    )
    
    return {"access_token": access_token, "token_type": "bearer"}


@app.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(user: UserCreate, db: Session = Depends(get_db)):
    """Create a new user."""
    # Check if username or email exists
    existing = db.query(User).filter(
        (User.username == user.username) | (User.email == user.email)
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username or email already registered"
        )
    
    # Create user
    db_user = User(
        username=user.username,
        email=user.email,
        hashed_password=get_password_hash(user.password),
        full_name=user.full_name,
        age=user.age,
        gender=user.gender,
        location=user.location
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return db_user


@app.post("/products", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(
    product: ProductCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new product."""
    # Check if product_id exists
    existing = db.query(Product).filter(Product.product_id == product.product_id).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Product ID already exists"
        )
    
    # Calculate discount
    discount = 0.0
    if product.original_price and product.original_price > product.price:
        discount = ((product.original_price - product.price) / product.original_price) * 100
    
    db_product = Product(
        **product.dict(),
        discount_percentage=discount
    )
    
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    
    return db_product


@app.get("/products/{product_id}", response_model=ProductResponse)
async def get_product(product_id: int, db: Session = Depends(get_db)):
    """Get product by ID."""
    product = db.query(Product).filter(Product.id == product_id).first()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    return product


@app.post("/interactions", status_code=status.HTTP_201_CREATED)
async def create_interaction(
    interaction: InteractionCreate,
    db: Session = Depends(get_db)
):
    """Record a user-product interaction."""
    # Ensure user and product exist
    user = db.query(User).filter(User.id == interaction.user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    product = db.query(Product).filter(Product.id == interaction.product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    db_interaction = Interaction(**interaction.dict())
    
    try:
        db.add(db_interaction)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid interaction data"
        )
    
    # Invalidate user's recommendation cache
    cache_key = f"recommendations:user:{interaction.user_id}"
    cache_manager.delete(cache_key)
    
    return {"status": "success", "message": "Interaction recorded"}


@app.post("/ratings", status_code=status.HTTP_201_CREATED)
async def create_rating(
    rating: RatingCreate,
    db: Session = Depends(get_db)
):
    """Submit a product rating."""
    # Check for existing rating
    existing = db.query(Rating).filter(
        Rating.user_id == rating.user_id,
        Rating.product_id == rating.product_id
    ).first()
    
    if existing:
        # Update existing rating
        existing.rating = rating.rating
        existing.review_text = rating.review_text
        existing.timestamp = datetime.utcnow()
    else:
        # Create new rating
        db_rating = Rating(**rating.dict())
        db.add(db_rating)
    
    db.commit()
    
    return {"status": "success", "message": "Rating submitted"}


@app.post("/recommendations", response_model=RecommendationResponse)
async def get_recommendations(
    request: RecommendationRequest,
    db: Session = Depends(get_db)
):
    """
    Get personalized recommendations for a user.
    
    This endpoint uses the hybrid recommendation engine combining:
    - Collaborative filtering
    - Content-based filtering
    - Deep learning models
    """
    # Check cache first
    cache_key = f"recommendations:user:{request.user_id}:k:{request.num_recommendations}"
    cached_result = cache_manager.get(cache_key)
    
    if cached_result:
        logger.info(f"Cache hit for user {request.user_id}")
        return json.loads(cached_result)
    
    # Verify user exists
    user = db.query(User).filter(User.id == request.user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Get user's interaction history
    user_interactions = []
    if request.exclude_purchased:
        purchased = db.query(Purchase.product_id).filter(
            Purchase.user_id == request.user_id
        ).all()
        user_interactions = [p[0] for p in purchased]
    
    # Get recommendations from hybrid model
    try:
        def _get_fallback_recommendations(limit: int, exclude_ids: Optional[set] = None):
            from sqlalchemy import func
            exclude_ids = exclude_ids or set()

            popular_query = db.query(
                Product,
                func.count(Interaction.id).label('interaction_count')
            ).outerjoin(Interaction).group_by(Product.id).order_by(
                func.count(Interaction.id).desc()
            )

            if exclude_ids:
                popular_query = popular_query.filter(~Product.id.in_(exclude_ids))

            popular_products = popular_query.limit(limit).all()

            if popular_products:
                return [(p.id, 0.8) for p, _ in popular_products]

            all_products_query = db.query(Product)
            if exclude_ids:
                all_products_query = all_products_query.filter(~Product.id.in_(exclude_ids))
            all_products = all_products_query.limit(limit).all()
            return [(p.id, 0.7) for p in all_products]

        if request.include_explanations:
            recommendations = hybrid_recommender.predict_with_explanation(
                user_id=request.user_id,
                top_k=request.num_recommendations,
                user_interactions=user_interactions if user_interactions else None
            )

            if not recommendations:
                fallback_recs = _get_fallback_recommendations(request.num_recommendations)
                recommendations = [
                    {
                        "product_id": product_id,
                        "score": score,
                        "explanation": "Popular product"
                    }
                    for product_id, score in fallback_recs
                ]
            
            # Fetch product details
            product_ids = [rec['product_id'] for rec in recommendations]
            products = db.query(Product).filter(Product.id.in_(product_ids)).all()
            product_map = {p.id: p for p in products}
            
            rec_items = []
            for rec in recommendations:
                prod = product_map.get(rec['product_id'])
                if prod:
                    rec_items.append(RecommendationItem(
                        product_id=prod.id,
                        product_name=prod.name,
                        category=prod.category,
                        price=prod.price,
                        score=rec['score'],
                        explanation=rec['explanation'],
                        image_url=prod.image_url
                    ))
        else:
            try:
                raw_recommendations = hybrid_recommender.predict(
                    user_id=request.user_id,
                    top_k=request.num_recommendations,
                    exclude_interacted=request.exclude_purchased,
                    user_interactions=user_interactions if user_interactions else None
                )
            except Exception as e:
                logger.warning(f"Model prediction failed for user {request.user_id}: {e}")
                raw_recommendations = []
            
            # FALLBACK: If no recommendations or empty list, return popular products
            logger.debug(f"Raw recommendations for user {request.user_id}: {raw_recommendations}")
            if not raw_recommendations:
                logger.info(f"No model recommendations for user {request.user_id}, using fallback with top_k={request.num_recommendations}")
                raw_recommendations = _get_fallback_recommendations(request.num_recommendations)
            
            # Fetch product details
            product_ids = [rec[0] for rec in raw_recommendations]
            products = db.query(Product).filter(Product.id.in_(product_ids)).all() if product_ids else []
            product_map = {p.id: p for p in products}
            
            rec_items = []
            for product_id, score in raw_recommendations:
                prod = product_map.get(product_id)
                if prod:
                    rec_items.append(RecommendationItem(
                        product_id=prod.id,
                        product_name=prod.name,
                        category=prod.category,
                        price=prod.price,
                        score=score,
                        image_url=prod.image_url
                    ))

            # If nothing matched or we got fewer than requested, fill from fallback
            if len(rec_items) < request.num_recommendations:
                existing_ids = {item.product_id for item in rec_items}
                fill_count = request.num_recommendations - len(rec_items)
                fallback_recs = _get_fallback_recommendations(fill_count, exclude_ids=existing_ids)
                if fallback_recs:
                    fallback_ids = [rec[0] for rec in fallback_recs]
                    fallback_products = db.query(Product).filter(Product.id.in_(fallback_ids)).all()
                    fallback_map = {p.id: p for p in fallback_products}
                    for product_id, score in fallback_recs:
                        prod = fallback_map.get(product_id)
                        if prod:
                            rec_items.append(RecommendationItem(
                                product_id=prod.id,
                                product_name=prod.name,
                                category=prod.category,
                                price=prod.price,
                                score=score,
                                image_url=prod.image_url
                            ))
        
        # Apply filters
        if request.filter_category:
            rec_items = [r for r in rec_items if r.category == request.filter_category]
        
        if request.filter_price_min is not None:
            rec_items = [r for r in rec_items if r.price >= request.filter_price_min]
        
        if request.filter_price_max is not None:
            rec_items = [r for r in rec_items if r.price <= request.filter_price_max]
        
        response = RecommendationResponse(
            user_id=request.user_id,
            recommendations=rec_items[:request.num_recommendations],
            model_version=settings.MODEL_VERSION,
            timestamp=datetime.utcnow(),
            metadata={
                "filters_applied": bool(request.filter_category or request.filter_price_min or request.filter_price_max)
            }
        )
        
        # Cache the result
        cache_manager.set(
            cache_key,
            json.dumps(response.dict(), default=str),
            ttl=settings.CACHE_TTL_RECOMMENDATIONS
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Error generating recommendations: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate recommendations"
        )


@app.get("/products/{product_id}/similar")
async def get_similar_products(
    product_id: int,
    top_k: int = 10,
    method: str = "hybrid",
    db: Session = Depends(get_db)
):
    """Get similar products."""
    # Verify product exists
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    # Get similar products
    try:
        similar = hybrid_recommender.get_similar_items(
            product_id=product_id,
            top_k=top_k,
            method=method
        )
        
        # Fetch product details
        similar_ids = [s[0] for s in similar]
        products = db.query(Product).filter(Product.id.in_(similar_ids)).all()
        product_map = {p.id: p for p in products}
        
        results = []
        for prod_id, score in similar:
            prod = product_map.get(prod_id)
            if prod:
                results.append({
                    "product_id": prod.id,
                    "product_name": prod.name,
                    "category": prod.category,
                    "price": prod.price,
                    "similarity_score": score,
                    "image_url": prod.image_url
                })
        
        return {"similar_products": results}
        
    except Exception as e:
        logger.error(f"Error finding similar products: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to find similar products"
        )


@app.get("/users/{user_id}/profile")
async def get_user_profile(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get user profile with statistics."""
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Get statistics
    total_interactions = db.query(Interaction).filter(Interaction.user_id == user_id).count()
    total_purchases = db.query(Purchase).filter(Purchase.user_id == user_id).count()
    total_ratings = db.query(Rating).filter(Rating.user_id == user_id).count()
    
    return {
        "user": UserResponse.from_orm(user),
        "statistics": {
            "total_interactions": total_interactions,
            "total_purchases": total_purchases,
            "total_ratings": total_ratings
        }
    }




# ==================== A/B Testing Endpoints ====================

@app.post("/ab-tests", response_model=ABTestResponse, status_code=status.HTTP_201_CREATED)
async def create_ab_test(test: ABTestCreate, db: Session = Depends(get_db)):
    """Create a new A/B test experiment."""
    existing = db.query(ABTest).filter(ABTest.test_name == test.test_name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Test name already exists")
    
    db_test = ABTest(
        test_name=test.test_name,
        description=test.description,
        variant_a=test.variant_a,
        variant_b=test.variant_b,
        status="active"
    )
    db.add(db_test)
    db.commit()
    db.refresh(db_test)
    return db_test


@app.get("/ab-tests/{test_id}", response_model=ABTestResponse)
async def get_ab_test(test_id: int, db: Session = Depends(get_db)):
    """Get A/B test details and current metrics."""
    test = db.query(ABTest).filter(ABTest.id == test_id).first()
    if not test:
        raise HTTPException(status_code=404, detail="Test not found")
    
    # Calculate metrics
    a_results = db.query(ABTestResult).filter(
        ABTestResult.test_id == test_id,
        ABTestResult.variant == "A"
    ).all()
    b_results = db.query(ABTestResult).filter(
        ABTestResult.test_id == test_id,
        ABTestResult.variant == "B"
    ).all()
    
    a_clicks = sum(1 for r in a_results if r.clicked)
    b_clicks = sum(1 for r in b_results if r.clicked)
    
    test.variant_a_clicks = len(a_results)
    test.variant_b_clicks = len(b_results)
    test.variant_a_ctr = a_clicks / len(a_results) if a_results else 0
    test.variant_b_ctr = b_clicks / len(b_results) if b_results else 0
    
    return test


@app.post("/ab-tests/{test_id}/results", status_code=status.HTTP_201_CREATED)
async def record_ab_test_result(
    test_id: int,
    result: ABTestResultCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Record result from A/B test."""
    test = db.query(ABTest).filter(ABTest.id == test_id).first()
    if not test or test.status != "active":
        raise HTTPException(status_code=404, detail="Active test not found")
    
    db_result = ABTestResult(
        test_id=test_id,
        user_id=current_user.id,
        product_id=result.product_id,
        variant=result.variant,
        clicked=result.clicked,
        purchased=result.purchased,
        dwell_time=result.dwell_time,
        recommendation_id=f"rec_{test_id}_{current_user.id}"
    )
    db.add(db_result)
    db.commit()
    
    return {"status": "recorded", "result_id": db_result.id}


@app.post("/ab-tests/{test_id}/end")
async def end_ab_test(test_id: int, db: Session = Depends(get_db)):
    """End an active A/B test."""
    test = db.query(ABTest).filter(ABTest.id == test_id).first()
    if not test:
        raise HTTPException(status_code=404, detail="Test not found")
    
    test.status = "completed"
    test.ended_at = datetime.utcnow()
    db.commit()
    
    return {"status": "completed", "test_id": test_id}


# ==================== User Feedback Endpoints ====================

@app.post("/feedback", response_model=UserFeedbackResponse, status_code=status.HTTP_201_CREATED)
async def create_feedback(
    feedback: UserFeedbackCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Submit feedback on a recommendation."""
    product = db.query(Product).filter(Product.id == feedback.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    db_feedback = UserFeedback(
        user_id=current_user.id,
        product_id=feedback.product_id,
        recommendation_id=feedback.recommendation_id,
        feedback_type=feedback.feedback_type,
        rating=feedback.rating,
        feedback_text=feedback.feedback_text,
        session_id=feedback.session_id
    )
    db.add(db_feedback)
    db.commit()
    db.refresh(db_feedback)
    
    return db_feedback


@app.get("/feedback/user/{user_id}", response_model=List[UserFeedbackResponse])
async def get_user_feedback(user_id: int, db: Session = Depends(get_db)):
    """Get all feedback from a user."""
    feedback = db.query(UserFeedback).filter(
        UserFeedback.user_id == user_id
    ).order_by(UserFeedback.timestamp.desc()).all()
    
    return feedback


@app.get("/feedback/analytics/{user_id}", response_model=FeedbackSummary)
async def get_feedback_analytics(user_id: int, db: Session = Depends(get_db)):
    """Get feedback analytics for a user."""
    feedback = db.query(UserFeedback).filter(UserFeedback.user_id == user_id).all()
    
    if not feedback:
        return FeedbackSummary(
            total_feedback=0,
            relevant_count=0,
            irrelevant_count=0,
            average_rating=0.0,
            feedback_types={}
        )
    
    feedback_types = {}
    relevant_count = 0
    irrelevant_count = 0
    ratings = [f.rating for f in feedback if f.rating]
    
    for f in feedback:
        feedback_types[f.feedback_type] = feedback_types.get(f.feedback_type, 0) + 1
        if f.feedback_type == "relevant":
            relevant_count += 1
        elif f.feedback_type == "irrelevant":
            irrelevant_count += 1
    
    avg_rating = sum(ratings) / len(ratings) if ratings else 0.0
    
    return FeedbackSummary(
        total_feedback=len(feedback),
        relevant_count=relevant_count,
        irrelevant_count=irrelevant_count,
        average_rating=avg_rating,
        feedback_types=feedback_types
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "api.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
