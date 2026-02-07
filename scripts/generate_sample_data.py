"""Sample data generator for testing recommendation engine."""
import random
import string
from datetime import datetime, timedelta
from database.models import User, Product, Interaction, Rating, Purchase, Base
from database.connection import SessionLocal, engine
from passlib.context import CryptContext
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class SampleDataGenerator:
    """Generate sample data for testing."""
    
    def __init__(self):
        """Initialize generator."""
        self.db = SessionLocal()
        
        # Product categories
        self.categories = [
            "Electronics", "Clothing", "Books", "Home & Kitchen",
            "Sports", "Beauty", "Toys", "Automotive"
        ]
        
        # Brands
        self.brands = [
            "Samsung", "Apple", "Sony", "Nike", "Adidas",
            "Amazon", "Generic", "Premium", "Budget", "Luxury"
        ]
        
        # Interaction types
        self.interaction_types = [
            "view", "click", "cart_add", "wishlist_add", "rating", "purchase"
        ]
    
    def create_tables(self):
        """Create database tables."""
        logger.info("Creating database tables...")
        Base.metadata.create_all(bind=engine)
        logger.info("✓ Tables created")
    
    def generate_users(self, num_users: int = 1000):
        """Generate sample users."""
        logger.info(f"Generating {num_users} users...")
        
        users = []
        for i in range(num_users):
            username = f"user_{i}_{self._random_string(5)}"
            email = f"{username}@example.com"
            
            user = User(
                username=username,
                email=email,
                hashed_password=pwd_context.hash("password123"),
                full_name=f"User {i}",
                age=random.randint(18, 70),
                gender=random.choice(["Male", "Female", "Other"]),
                location=random.choice(["New York", "Los Angeles", "Chicago", "Houston", "Phoenix"])
            )
            users.append(user)
        
        self.db.bulk_save_objects(users)
        self.db.commit()
        
        logger.info(f"✓ Generated {num_users} users")
        return users
    
    def generate_products(self, num_products: int = 5000):
        """Generate sample products."""
        logger.info(f"Generating {num_products} products...")
        
        products = []
        for i in range(num_products):
            category = random.choice(self.categories)
            brand = random.choice(self.brands)
            price = round(random.uniform(10, 1000), 2)
            original_price = price * random.uniform(1.0, 1.5)
            
            product = Product(
                product_id=f"PROD-{i:06d}",
                name=f"{brand} {category} Product {i}",
                description=f"High-quality {category.lower()} product from {brand}. "
                           f"Features include advanced technology and premium materials.",
                category=category,
                subcategory=f"{category} Sub-category",
                brand=brand,
                price=price,
                original_price=round(original_price, 2),
                discount_percentage=round(((original_price - price) / original_price) * 100, 2),
                stock_quantity=random.randint(0, 500),
                image_url=f"https://example.com/images/product_{i}.jpg"
            )
            products.append(product)
        
        self.db.bulk_save_objects(products)
        self.db.commit()
        
        logger.info(f"✓ Generated {num_products} products")
        return products
    
    def generate_interactions(self, num_interactions: int = 50000):
        """Generate sample interactions."""
        logger.info(f"Generating {num_interactions} interactions...")
        
        # Get user and product IDs
        user_ids = [u.id for u in self.db.query(User.id).all()]
        product_ids = [p.id for p in self.db.query(Product.id).all()]
        
        interactions = []
        base_time = datetime.utcnow() - timedelta(days=365)
        
        for i in range(num_interactions):
            interaction = Interaction(
                user_id=random.choice(user_ids),
                product_id=random.choice(product_ids),
                interaction_type=random.choice(self.interaction_types),
                interaction_value=round(random.uniform(0.1, 5.0), 2),
                timestamp=base_time + timedelta(seconds=random.randint(0, 365*24*3600)),
                session_id=f"session_{self._random_string(8)}",
                device_type=random.choice(["mobile", "desktop", "tablet"])
            )
            interactions.append(interaction)
        
        self.db.bulk_save_objects(interactions)
        self.db.commit()
        
        logger.info(f"✓ Generated {num_interactions} interactions")
    
    def generate_ratings(self, num_ratings: int = 10000):
        """Generate sample ratings."""
        logger.info(f"Generating {num_ratings} ratings...")
        
        user_ids = [u.id for u in self.db.query(User.id).all()]
        product_ids = [p.id for p in self.db.query(Product.id).all()]
        
        ratings = []
        rated_pairs = set()
        
        while len(ratings) < num_ratings:
            user_id = random.choice(user_ids)
            product_id = random.choice(product_ids)
            pair = (user_id, product_id)
            
            if pair not in rated_pairs:
                rated_pairs.add(pair)
                
                rating = Rating(
                    user_id=user_id,
                    product_id=product_id,
                    rating=round(random.uniform(1.0, 5.0), 1),
                    review_text=f"Sample review text for product {product_id}",
                    timestamp=datetime.utcnow() - timedelta(days=random.randint(0, 365)),
                    helpful_count=random.randint(0, 100)
                )
                ratings.append(rating)
        
        self.db.bulk_save_objects(ratings)
        self.db.commit()
        
        logger.info(f"✓ Generated {num_ratings} ratings")
    
    def generate_purchases(self, num_purchases: int = 5000):
        """Generate sample purchases."""
        logger.info(f"Generating {num_purchases} purchases...")
        
        user_ids = [u.id for u in self.db.query(User.id).all()]
        products = self.db.query(Product).all()
        
        purchases = []
        
        for i in range(num_purchases):
            product = random.choice(products)
            quantity = random.randint(1, 5)
            
            purchase = Purchase(
                user_id=random.choice(user_ids),
                product_id=product.id,
                quantity=quantity,
                price_paid=product.price * quantity,
                timestamp=datetime.utcnow() - timedelta(days=random.randint(0, 365)),
                order_id=f"ORDER-{self._random_string(10)}"
            )
            purchases.append(purchase)
        
        self.db.bulk_save_objects(purchases)
        self.db.commit()
        
        logger.info(f"✓ Generated {num_purchases} purchases")
    
    def _random_string(self, length: int) -> str:
        """Generate random string."""
        return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))
    
    def generate_all(
        self,
        num_users: int = 1000,
        num_products: int = 5000,
        num_interactions: int = 50000,
        num_ratings: int = 10000,
        num_purchases: int = 5000
    ):
        """Generate all sample data."""
        logger.info("="*80)
        logger.info("Starting Sample Data Generation")
        logger.info("="*80)
        
        self.create_tables()
        self.generate_users(num_users)
        self.generate_products(num_products)
        self.generate_interactions(num_interactions)
        self.generate_ratings(num_ratings)
        self.generate_purchases(num_purchases)
        
        logger.info("="*80)
        logger.info("Sample Data Generation Completed!")
        logger.info("="*80)
        logger.info(f"Users: {num_users}")
        logger.info(f"Products: {num_products}")
        logger.info(f"Interactions: {num_interactions}")
        logger.info(f"Ratings: {num_ratings}")
        logger.info(f"Purchases: {num_purchases}")
        logger.info("="*80)
        
        self.db.close()


if __name__ == "__main__":
    generator = SampleDataGenerator()
    generator.generate_all(
        num_users=1000,
        num_products=5000,
        num_interactions=50000,
        num_ratings=10000,
        num_purchases=5000
    )
