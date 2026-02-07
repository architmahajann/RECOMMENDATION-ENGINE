"""Insert test interactions into database."""
from database.connection import SessionLocal
from database.models import Interaction
from datetime import datetime

db = SessionLocal()

# Create sample interactions
interactions = [
    Interaction(user_id=1, product_id=1, interaction_type="view", interaction_value=1.0),
    Interaction(user_id=1, product_id=2, interaction_type="click", interaction_value=2.0),
    Interaction(user_id=1, product_id=3, interaction_type="cart_add", interaction_value=3.0),
]

for inter in interactions:
    db.add(inter)

db.commit()
print("✅ Inserted 3 interactions successfully!")

# Verify
count = db.query(Interaction).count()
print(f"Total interactions in DB: {count}")

for i in db.query(Interaction).all():
    print(f"  - User {i.user_id}, Product {i.product_id}, Type: {i.interaction_type}")
