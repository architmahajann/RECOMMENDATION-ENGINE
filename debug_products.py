from database.connection import SessionLocal
from database.models import Product, Interaction
from sqlalchemy import func

db = SessionLocal()

# Get all products
products = db.query(Product).all()
print(f'Total products: {len(products)}')
print('First 10 products:')
for p in products[:10]:
    print(f'  ID: {p.id}, Name: {p.name}')

# Check interactions for user 1
interactions = db.query(Interaction).filter(Interaction.user_id == 1).all()
print(f'\nUser 1 interactions: {len(interactions)}')

# Get popular products
popular = db.query(
    Product,
    func.count(Interaction.id).label('interaction_count')
).outerjoin(Interaction).group_by(Product.id).order_by(
    func.count(Interaction.id).desc()
).limit(5).all()

print(f'\nTop 5 popular products:')
for product, count in popular:
    print(f'  {product.name}: {count} interactions')

db.close()
