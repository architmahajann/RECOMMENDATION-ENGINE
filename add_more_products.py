"""
Script to add more products to the recommendation database
"""
import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database.models import Product
from datetime import datetime

# Database configuration
DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/recommendation_engine"

def add_products():
    """Add diverse products to the database"""
    engine = create_engine(DATABASE_URL)
    Session = sessionmaker(bind=engine)
    session = Session()
    
    # Additional products to add
    new_products = [
        # Electronics
        {"product_id": "ELEC-001", "name": "Samsung Galaxy S24", "category": "Electronics", "price": 899.99, "description": "Latest Samsung flagship smartphone with AI features", "brand": "Samsung"},
        {"product_id": "ELEC-002", "name": "iPad Pro 12.9", "category": "Electronics", "price": 1199.99, "description": "Powerful tablet with M2 chip", "brand": "Apple"},
        {"product_id": "ELEC-003", "name": "Sony WH-1000XM5", "category": "Electronics", "price": 399.99, "description": "Premium noise-cancelling headphones", "brand": "Sony"},
        {"product_id": "ELEC-004", "name": "Apple Watch Series 9", "category": "Electronics", "price": 429.99, "description": "Latest smartwatch with health tracking", "brand": "Apple"},
        {"product_id": "ELEC-005", "name": "Dell XPS 15", "category": "Electronics", "price": 1799.99, "description": "High-performance laptop for professionals", "brand": "Dell"},
        {"product_id": "ELEC-006", "name": "LG OLED TV 55\"", "category": "Electronics", "price": 1499.99, "description": "4K OLED smart TV with stunning picture quality", "brand": "LG"},
        {"product_id": "ELEC-007", "name": "Canon EOS R6", "category": "Electronics", "price": 2499.99, "description": "Professional mirrorless camera", "brand": "Canon"},
        {"product_id": "ELEC-008", "name": "Google Pixel 8 Pro", "category": "Electronics", "price": 999.99, "description": "Google's flagship with AI features", "brand": "Google"},
        {"product_id": "ELEC-009", "name": "Surface Laptop 5", "category": "Electronics", "price": 1299.99, "description": "Premium Windows laptop", "brand": "Microsoft"},
        {"product_id": "ELEC-010", "name": "Kindle Paperwhite", "category": "Electronics", "price": 139.99, "description": "Waterproof e-reader with glare-free display", "brand": "Amazon"},
        
        # Fashion
        {"product_id": "FASH-001", "name": "Nike Air Max 270", "category": "Fashion", "price": 159.99, "description": "Comfortable running shoes with Air cushioning", "brand": "Nike"},
        {"product_id": "FASH-002", "name": "Levi's 501 Jeans", "category": "Fashion", "price": 89.99, "description": "Classic straight-fit denim jeans", "brand": "Levi's"},
        {"product_id": "FASH-003", "name": "Ray-Ban Aviator Sunglasses", "category": "Fashion", "price": 179.99, "description": "Iconic aviator style sunglasses", "brand": "Ray-Ban"},
        {"product_id": "FASH-004", "name": "Adidas Ultraboost", "category": "Fashion", "price": 189.99, "description": "Premium running shoes with Boost technology", "brand": "Adidas"},
        {"product_id": "FASH-005", "name": "North Face Jacket", "category": "Fashion", "price": 299.99, "description": "Waterproof and insulated outdoor jacket", "brand": "The North Face"},
        {"product_id": "FASH-006", "name": "Tommy Hilfiger Polo Shirt", "category": "Fashion", "price": 69.99, "description": "Classic polo shirt", "brand": "Tommy Hilfiger"},
        {"product_id": "FASH-007", "name": "Converse Chuck Taylor", "category": "Fashion", "price": 65.00, "description": "Iconic canvas sneakers", "brand": "Converse"},
        
        # Home & Kitchen
        {"product_id": "HOME-001", "name": "Instant Pot Duo", "category": "Home & Kitchen", "price": 99.99, "description": "7-in-1 multi-function pressure cooker", "brand": "Instant Pot"},
        {"product_id": "HOME-002", "name": "Dyson V15 Vacuum", "category": "Home & Kitchen", "price": 649.99, "description": "Cordless vacuum with laser detection", "brand": "Dyson"},
        {"product_id": "HOME-003", "name": "KitchenAid Stand Mixer", "category": "Home & Kitchen", "price": 449.99, "description": "Professional-grade stand mixer", "brand": "KitchenAid"},
        {"product_id": "HOME-004", "name": "Nespresso Vertuo", "category": "Home & Kitchen", "price": 199.99, "description": "Coffee and espresso maker", "brand": "Nespresso"},
        {"product_id": "HOME-005", "name": "iRobot Roomba j7+", "category": "Home & Kitchen", "price": 799.99, "description": "Self-emptying robot vacuum", "brand": "iRobot"},
        {"product_id": "HOME-006", "name": "Ninja Air Fryer", "category": "Home & Kitchen", "price": 129.99, "description": "Large capacity air fryer", "brand": "Ninja"},
        
        # Books
        {"product_id": "BOOK-001", "name": "Atomic Habits", "category": "Books", "price": 16.99, "description": "Bestselling book on building good habits", "brand": "Penguin"},
        {"product_id": "BOOK-002", "name": "The Psychology of Money", "category": "Books", "price": 18.99, "description": "Financial wisdom and investment insights", "brand": "Harriman House"},
        {"product_id": "BOOK-003", "name": "Educated by Tara Westover", "category": "Books", "price": 14.99, "description": "Memoir about education and family", "brand": "Random House"},
        {"product_id": "BOOK-004", "name": "Sapiens", "category": "Books", "price": 19.99, "description": "A brief history of humankind", "brand": "Harper"},
        
        # Sports & Outdoors
        {"product_id": "SPRT-001", "name": "Yoga Mat Premium", "category": "Sports & Outdoors", "price": 49.99, "description": "Non-slip yoga mat with extra cushioning", "brand": "Manduka"},
        {"product_id": "SPRT-002", "name": "Fitbit Charge 6", "category": "Sports & Outdoors", "price": 159.99, "description": "Advanced fitness tracker with GPS", "brand": "Fitbit"},
        {"product_id": "SPRT-003", "name": "Coleman Camping Tent", "category": "Sports & Outdoors", "price": 189.99, "description": "4-person weatherproof camping tent", "brand": "Coleman"},
        {"product_id": "SPRT-004", "name": "Hydro Flask Water Bottle", "category": "Sports & Outdoors", "price": 44.99, "description": "Insulated stainless steel water bottle", "brand": "Hydro Flask"},
        {"product_id": "SPRT-005", "name": "Bowflex Adjustable Dumbbells", "category": "Sports & Outdoors", "price": 349.99, "description": "Space-saving adjustable weights", "brand": "Bowflex"},
        
        # Beauty & Personal Care
        {"product_id": "BEAU-001", "name": "Dyson Airwrap", "category": "Beauty & Personal Care", "price": 599.99, "description": "Multi-styler for hair styling", "brand": "Dyson"},
        {"product_id": "BEAU-002", "name": "Oral-B iO Electric Toothbrush", "category": "Beauty & Personal Care", "price": 299.99, "description": "AI-powered electric toothbrush", "brand": "Oral-B"},
        {"product_id": "BEAU-003", "name": "La Mer Moisturizing Cream", "category": "Beauty & Personal Care", "price": 345.00, "description": "Luxury face moisturizer", "brand": "La Mer"},
        {"product_id": "BEAU-004", "name": "Foreo Luna Mini", "category": "Beauty & Personal Care", "price": 139.00, "description": "Facial cleansing brush", "brand": "Foreo"},
    ]
    
    try:
        # Check existing products
        existing_count = session.query(Product).count()
        print(f"Current products in database: {existing_count}")
        
        # Add new products
        added = 0
        for product_data in new_products:
            # Check if product already exists
            existing = session.query(Product).filter_by(product_id=product_data["product_id"]).first()
            if not existing:
                product = Product(
                    product_id=product_data["product_id"],
                    name=product_data["name"],
                    category=product_data["category"],
                    price=product_data["price"],
                    description=product_data.get("description", ""),
                    brand=product_data.get("brand", ""),
                    stock_quantity=100,  # Default stock
                    created_at=datetime.utcnow()
                )
                session.add(product)
                added += 1
        
        session.commit()
        
        # Check final count
        final_count = session.query(Product).count()
        print(f"\n✅ Successfully added {added} new products!")
        print(f"Total products in database: {final_count}")
        
        # Show category breakdown
        from sqlalchemy import func
        categories = session.query(
            Product.category, 
            func.count(Product.id).label('count')
        ).group_by(Product.category).all()
        
        print("\nProducts by category:")
        for category, count in categories:
            print(f"  - {category}: {count}")
        
    except Exception as e:
        print(f"❌ Error adding products: {e}")
        session.rollback()
    finally:
        session.close()

if __name__ == "__main__":
    add_products()
