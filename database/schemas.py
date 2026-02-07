"""Pydantic schemas for API request/response validation."""
from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class InteractionType(str, Enum):
    """Types of user-product interactions."""
    VIEW = "view"
    CLICK = "click"
    CART_ADD = "cart_add"
    CART_REMOVE = "cart_remove"
    WISHLIST_ADD = "wishlist_add"
    PURCHASE = "purchase"
    RATING = "rating"


# User Schemas
class UserBase(BaseModel):
    """Base user schema."""
    username: str = Field(..., min_length=3, max_length=100)
    email: EmailStr
    full_name: Optional[str] = None
    age: Optional[int] = Field(None, ge=13, le=120)
    gender: Optional[str] = None
    location: Optional[str] = None


class UserCreate(UserBase):
    """Schema for creating a new user."""
    password: str = Field(..., min_length=8)


class UserUpdate(BaseModel):
    """Schema for updating user information."""
    full_name: Optional[str] = None
    age: Optional[int] = Field(None, ge=13, le=120)
    gender: Optional[str] = None
    location: Optional[str] = None


class UserResponse(UserBase):
    """Schema for user response."""
    id: int
    created_at: datetime
    is_active: bool
    
    class Config:
        from_attributes = True


# Product Schemas
class ProductBase(BaseModel):
    """Base product schema."""
    product_id: str
    name: str
    description: Optional[str] = None
    category: str
    subcategory: Optional[str] = None
    brand: Optional[str] = None
    price: float = Field(..., gt=0)
    original_price: Optional[float] = None
    stock_quantity: int = Field(default=0, ge=0)
    image_url: Optional[str] = None


class ProductCreate(ProductBase):
    """Schema for creating a new product."""
    pass


class ProductUpdate(BaseModel):
    """Schema for updating product information."""
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = Field(None, gt=0)
    stock_quantity: Optional[int] = Field(None, ge=0)
    is_active: Optional[bool] = None


class ProductResponse(ProductBase):
    """Schema for product response."""
    id: int
    discount_percentage: float
    created_at: datetime
    is_active: bool
    
    class Config:
        from_attributes = True


# Interaction Schemas
class InteractionCreate(BaseModel):
    """Schema for creating an interaction."""
    user_id: int
    product_id: int
    interaction_type: InteractionType
    interaction_value: float = Field(default=1.0, ge=0, le=10)
    session_id: Optional[str] = None
    device_type: Optional[str] = None


class InteractionResponse(InteractionCreate):
    """Schema for interaction response."""
    id: int
    timestamp: datetime
    
    class Config:
        from_attributes = True


# Rating Schemas
class RatingCreate(BaseModel):
    """Schema for creating a rating."""
    user_id: int
    product_id: int
    rating: float = Field(..., ge=1.0, le=5.0)
    review_text: Optional[str] = None


class RatingResponse(RatingCreate):
    """Schema for rating response."""
    id: int
    timestamp: datetime
    helpful_count: int
    
    class Config:
        from_attributes = True


# Purchase Schemas
class PurchaseCreate(BaseModel):
    """Schema for creating a purchase record."""
    user_id: int
    product_id: int
    quantity: int = Field(..., ge=1)
    price_paid: float = Field(..., gt=0)
    order_id: str


class PurchaseResponse(PurchaseCreate):
    """Schema for purchase response."""
    id: int
    timestamp: datetime
    
    class Config:
        from_attributes = True


# Recommendation Schemas
class RecommendationRequest(BaseModel):
    """Schema for recommendation request."""
    user_id: int
    num_recommendations: int = Field(default=10, ge=1, le=100)
    filter_category: Optional[str] = None
    filter_price_min: Optional[float] = Field(None, ge=0)
    filter_price_max: Optional[float] = None
    exclude_purchased: bool = True
    include_explanations: bool = False


class RecommendationItem(BaseModel):
    """Schema for a single recommendation item."""
    product_id: int
    product_name: str
    category: str
    price: float
    score: float
    explanation: Optional[str] = None
    image_url: Optional[str] = None


class RecommendationResponse(BaseModel):
    """Schema for recommendation response."""
    user_id: int
    recommendations: List[RecommendationItem]
    model_version: str
    timestamp: datetime
    metadata: Optional[Dict[str, Any]] = None


# Model Training Schemas
class TrainingConfig(BaseModel):
    """Schema for model training configuration."""
    model_type: str  # collaborative, content_based, deep_learning, hybrid
    batch_size: int = Field(default=256, ge=1)
    epochs: int = Field(default=50, ge=1)
    learning_rate: float = Field(default=0.001, gt=0)
    embedding_dim: int = Field(default=128, ge=16)
    validation_split: float = Field(default=0.2, gt=0, lt=1)


class TrainingStatus(BaseModel):
    """Schema for training status."""
    job_id: str
    status: str  # pending, running, completed, failed
    progress: float = Field(default=0.0, ge=0, le=100)
    current_epoch: Optional[int] = None
    metrics: Optional[Dict[str, float]] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None


# Metrics Schemas
class ModelMetricsResponse(BaseModel):
    """Schema for model metrics response."""
    model_name: str
    model_version: str
    metrics: Dict[str, float]
    timestamp: datetime
    metadata: Optional[Dict[str, Any]] = None


# A/B Testing Schemas
class ABTestCreate(BaseModel):
    """Schema for creating A/B test."""
    test_name: str
    description: Optional[str] = None
    variant_a: str  # Algorithm name
    variant_b: str  # Algorithm name


class ABTestResponse(BaseModel):
    """Schema for A/B test response."""
    id: int
    test_name: str
    status: str
    variant_a: str
    variant_b: str
    variant_a_ctr: float
    variant_b_ctr: float
    variant_a_clicks: int
    variant_b_clicks: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class ABTestResultCreate(BaseModel):
    """Schema for creating A/B test result."""
    test_id: int
    product_id: int
    variant: str  # A or B
    clicked: bool = False
    purchased: bool = False
    dwell_time: int = 0


class UserFeedbackCreate(BaseModel):
    """Schema for creating user feedback."""
    product_id: int
    recommendation_id: Optional[str] = None
    feedback_type: str  # "relevant", "irrelevant", "loved", "hated"
    rating: Optional[int] = Field(None, ge=1, le=5)
    feedback_text: Optional[str] = None
    session_id: Optional[str] = None


class UserFeedbackResponse(BaseModel):
    """Schema for feedback response."""
    id: int
    user_id: int
    product_id: int
    feedback_type: str
    rating: Optional[int] = None
    timestamp: datetime
    
    class Config:
        from_attributes = True


class FeedbackSummary(BaseModel):
    """Schema for feedback summary analytics."""
    total_feedback: int
    relevant_count: int
    irrelevant_count: int
    average_rating: float
    feedback_types: Dict[str, int]


# Authentication Schemas
class Token(BaseModel):
    """Schema for authentication token."""
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Schema for token data."""
    username: Optional[str] = None
    user_id: Optional[int] = None
