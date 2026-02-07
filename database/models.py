"""Database models for the recommendation engine."""
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Index, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class User(Base):
    """User model for storing user information."""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255))
    age = Column(Integer)
    gender = Column(String(20))
    location = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    interactions = relationship("Interaction", back_populates="user", cascade="all, delete-orphan")
    ratings = relationship("Rating", back_populates="user", cascade="all, delete-orphan")
    purchases = relationship("Purchase", back_populates="user", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<User(id={self.id}, username={self.username})>"


class Product(Base):
    """Product model for storing product information."""
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(String(100), unique=True, index=True, nullable=False)
    name = Column(String(500), nullable=False)
    description = Column(Text)
    category = Column(String(100), index=True)
    subcategory = Column(String(100))
    brand = Column(String(100), index=True)
    price = Column(Float, nullable=False)
    original_price = Column(Float)
    discount_percentage = Column(Float, default=0.0)
    stock_quantity = Column(Integer, default=0)
    image_url = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    interactions = relationship("Interaction", back_populates="product", cascade="all, delete-orphan")
    ratings = relationship("Rating", back_populates="product", cascade="all, delete-orphan")
    purchases = relationship("Purchase", back_populates="product", cascade="all, delete-orphan")
    features = relationship("ProductFeature", back_populates="product", cascade="all, delete-orphan")
    
    # Indexes
    __table_args__ = (
        Index('idx_category_price', 'category', 'price'),
        Index('idx_brand_category', 'brand', 'category'),
    )
    
    def __repr__(self):
        return f"<Product(id={self.id}, product_id={self.product_id}, name={self.name})>"


class Interaction(Base):
    """User-Product interaction model (views, clicks, cart adds, etc.)."""
    __tablename__ = "interactions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False, index=True)
    interaction_type = Column(String(50), nullable=False)  # view, click, cart_add, wishlist, etc.
    interaction_value = Column(Float, default=1.0)  # Weighted interaction strength
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    session_id = Column(String(100))
    device_type = Column(String(50))
    
    # Relationships
    user = relationship("User", back_populates="interactions")
    product = relationship("Product", back_populates="interactions")
    
    # Indexes
    __table_args__ = (
        Index('idx_user_product', 'user_id', 'product_id'),
        Index('idx_user_timestamp', 'user_id', 'timestamp'),
        Index('idx_interaction_type', 'interaction_type'),
    )
    
    def __repr__(self):
        return f"<Interaction(user_id={self.user_id}, product_id={self.product_id}, type={self.interaction_type})>"


class Rating(Base):
    """User product ratings."""
    __tablename__ = "ratings"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False, index=True)
    rating = Column(Float, nullable=False)  # 1-5 scale
    review_text = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)
    helpful_count = Column(Integer, default=0)
    
    # Relationships
    user = relationship("User", back_populates="ratings")
    product = relationship("Product", back_populates="ratings")
    
    # Indexes
    __table_args__ = (
        Index('idx_user_product_rating', 'user_id', 'product_id', unique=True),
        Index('idx_product_rating', 'product_id', 'rating'),
    )
    
    def __repr__(self):
        return f"<Rating(user_id={self.user_id}, product_id={self.product_id}, rating={self.rating})>"


class Purchase(Base):
    """Purchase history model."""
    __tablename__ = "purchases"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False, index=True)
    quantity = Column(Integer, default=1)
    price_paid = Column(Float, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    order_id = Column(String(100), index=True)
    
    # Relationships
    user = relationship("User", back_populates="purchases")
    product = relationship("Product", back_populates="purchases")
    
    # Indexes
    __table_args__ = (
        Index('idx_purchase_user_timestamp', 'user_id', 'timestamp'),
        Index('idx_order_id', 'order_id'),
    )
    
    def __repr__(self):
        return f"<Purchase(user_id={self.user_id}, product_id={self.product_id}, order_id={self.order_id})>"


class ProductFeature(Base):
    """Extracted features from products (for content-based filtering)."""
    __tablename__ = "product_features"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False, index=True, unique=True)
    tfidf_features = Column(Text)  # JSON string of TF-IDF features
    embedding_features = Column(Text)  # JSON string of embedding vector
    extracted_keywords = Column(Text)  # JSON array of keywords
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    product = relationship("Product", back_populates="features")
    
    def __repr__(self):
        return f"<ProductFeature(product_id={self.product_id})>"


class ModelMetrics(Base):
    """Store model performance metrics over time."""
    __tablename__ = "model_metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    model_name = Column(String(100), nullable=False, index=True)
    model_version = Column(String(50), nullable=False)
    metric_name = Column(String(100), nullable=False)
    metric_value = Column(Float, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    extra_info = Column(Text)  # JSON string for additional info


class ABTest(Base):
    """A/B test experiments for recommendation algorithms."""
    __tablename__ = "ab_tests"
    
    id = Column(Integer, primary_key=True, index=True)
    test_name = Column(String(255), nullable=False, unique=True, index=True)
    description = Column(Text)
    variant_a = Column(String(100), nullable=False)  # Algorithm A (e.g., "collaborative")
    variant_b = Column(String(100), nullable=False)  # Algorithm B (e.g., "hybrid")
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    ended_at = Column(DateTime, nullable=True)
    status = Column(String(50), default="active")  # active, completed, paused
    
    # Metrics
    variant_a_clicks = Column(Integer, default=0)
    variant_b_clicks = Column(Integer, default=0)
    variant_a_purchases = Column(Integer, default=0)
    variant_b_purchases = Column(Integer, default=0)
    variant_a_ctr = Column(Float, default=0.0)  # Click-through rate
    variant_b_ctr = Column(Float, default=0.0)
    
    # Relationships
    test_results = relationship("ABTestResult", back_populates="test", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<ABTest(test_name={self.test_name}, status={self.status})>"


class ABTestResult(Base):
    """Individual results from A/B test experiments."""
    __tablename__ = "ab_test_results"
    
    id = Column(Integer, primary_key=True, index=True)
    test_id = Column(Integer, ForeignKey("ab_tests.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    recommendation_id = Column(String(100), nullable=False)
    variant = Column(String(50), nullable=False)  # A or B
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    clicked = Column(Boolean, default=False)
    purchased = Column(Boolean, default=False)
    dwell_time = Column(Integer, default=0)  # Seconds spent on recommendation
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    test = relationship("ABTest", back_populates="test_results")
    
    __table_args__ = (
        Index('idx_test_user', 'test_id', 'user_id'),
        Index('idx_test_variant', 'test_id', 'variant'),
    )
    
    def __repr__(self):
        return f"<ABTestResult(test_id={self.test_id}, variant={self.variant})>"


class UserFeedback(Base):
    """User feedback on recommendations."""
    __tablename__ = "user_feedback"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False, index=True)
    recommendation_id = Column(String(100))  # ID of the recommendation shown
    feedback_type = Column(String(50), nullable=False)  # "relevant", "irrelevant", "loved", "hated"
    rating = Column(Integer)  # 1-5 scale for explicit feedback
    feedback_text = Column(Text)  # Optional comment from user
    session_id = Column(String(100), index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    user = relationship("User")
    product = relationship("Product")
    
    __table_args__ = (
        Index('idx_user_feedback_timestamp', 'user_id', 'timestamp'),
        Index('idx_feedback_type', 'feedback_type'),
    )
    
    def __repr__(self):
        return f"<UserFeedback(user_id={self.user_id}, product_id={self.product_id}, type={self.feedback_type})>"
