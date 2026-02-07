"""Database connection management."""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool
from redis import Redis
try:
    from motor.motor_asyncio import AsyncIOMotorClient
except ImportError:
    AsyncIOMotorClient = None
from typing import Generator, Optional
import logging
from config import settings

logger = logging.getLogger(__name__)

# PostgreSQL Engine
engine = create_engine(
    settings.database_url,
    poolclass=QueuePool,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
    echo=settings.DEBUG,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    """
    Dependency for getting database session.
    
    Yields:
        Session: SQLAlchemy database session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Redis Connection
redis_client = Redis(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    db=settings.REDIS_DB,
    password=settings.REDIS_PASSWORD,
    decode_responses=True,
    socket_timeout=5,
    socket_connect_timeout=5,
)


def get_redis() -> Redis:
    """
    Get Redis client.
    
    Returns:
        Redis: Redis client instance
    """
    return redis_client


# MongoDB Connection (for storing product metadata and embeddings)
if AsyncIOMotorClient:
    mongodb_client = AsyncIOMotorClient(settings.MONGODB_URL)
    mongodb = mongodb_client[settings.MONGODB_DB]
else:
    mongodb_client = None
    mongodb = None


def get_mongodb():
    """
    Get MongoDB database instance.
    
    Returns:
        Database: MongoDB database instance or None if not available
    """
    return mongodb


async def init_mongodb_indexes():
    """Initialize MongoDB indexes for optimal query performance."""
    if mongodb is None:
        logger.warning("MongoDB not available, skipping index creation")
        return
    
    try:
        # Product embeddings collection
        await mongodb.product_embeddings.create_index([("product_id", 1)], unique=True)
        await mongodb.product_embeddings.create_index([("category", 1)])
        
        # User embeddings collection
        await mongodb.user_embeddings.create_index([("user_id", 1)], unique=True)
        await mongodb.user_embeddings.create_index([("updated_at", -1)])
        
        logger.info("MongoDB indexes created successfully")
    except Exception as e:
        logger.error(f"Error creating MongoDB indexes: {e}")


def test_connections():
    """Test all database connections."""
    try:
        # Test PostgreSQL
        with engine.connect() as conn:
            conn.execute("SELECT 1")
        logger.info("PostgreSQL connection successful")
        
        # Test Redis
        redis_client.ping()
        logger.info("Redis connection successful")
        
        # Test MongoDB
        if mongodb_client:
            try:
                mongodb_client.server_info()
                logger.info("MongoDB connection successful")
            except Exception as e:
                logger.warning(f"MongoDB not available: {e}")
        else:
            logger.warning("MongoDB driver not installed")
        
        return True
    except Exception as e:
        logger.error(f"Database connection test failed: {e}")
        return False
