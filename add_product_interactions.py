"""
Add interactions for new products to help recommendation system
"""
import random
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database.models import Interaction, User, Product
from datetime import datetime, timedelta

DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/recommendation_engine"

def add_interactions():
    """Add diverse interactions across all products"""
    engine = create_engine(DATABASE_URL)
    Session = sessionmaker(bind=engine)
    session = Session()
    
    try:
        # Get all users and products
        users = session.query(User).all()
        products = session.query(Product).all()
        
        print(f"Users: {len(users)}, Products: {len(products)}")
        
        interaction_types = [
            ('view', 0.3),
            ('click', 0.5),
            ('cart_add', 0.8),
            ('purchase', 1.0),
            ('wishlist', 0.6)
        ]
        
        added = 0
        
        # Generate interactions for each user
        for user in users:
            # Each user interacts with 10-20 random products
            num_interactions = random.randint(10, 20)
            selected_products = random.sample(products, min(num_interactions, len(products)))
            
            for product in selected_products:
                # Random number of interactions per product (1-3)
                for _ in range(random.randint(1, 3)):
                    interaction_type, value = random.choice(interaction_types)
                    
                    # Random timestamp within last 30 days
                    days_ago = random.randint(0, 30)
                    timestamp = datetime.utcnow() - timedelta(days=days_ago)
                    
                    interaction = Interaction(
                        user_id=user.id,
                        product_id=product.id,
                        interaction_type=interaction_type,
                        interaction_value=value,
                        timestamp=timestamp
                    )
                    session.add(interaction)
                    added += 1
        
        session.commit()
        
        # Get stats
        total_interactions = session.query(Interaction).count()
        print(f"\n✅ Successfully added {added} new interactions!")
        print(f"Total interactions in database: {total_interactions}")
        
        # Show breakdown by type
        from sqlalchemy import func
        by_type = session.query(
            Interaction.interaction_type,
            func.count(Interaction.id).label('count')
        ).group_by(Interaction.interaction_type).all()
        
        print("\nInteractions by type:")
        for itype, count in by_type:
            print(f"  - {itype}: {count}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        session.rollback()
    finally:
        session.close()

if __name__ == "__main__":
    add_interactions()
