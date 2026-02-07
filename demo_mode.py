"""Demo mode - Recommendation engine without external databases."""
import json
from pathlib import Path
from datetime import datetime, timedelta
import random
from typing import List, Dict

class DemoRecommendationEngine:
    """Simplified recommendation engine for demo purposes."""
    
    def __init__(self):
        """Initialize with sample data."""
        self.products = self._generate_sample_products()
        self.users = self._generate_sample_users()
        self.interactions = self._generate_sample_interactions()
        print("✓ Demo Engine Initialized")
        print(f"  - {len(self.products)} products")
        print(f"  - {len(self.users)} users")
        print(f"  - {len(self.interactions)} interactions")
    
    def _generate_sample_products(self) -> List[Dict]:
        """Generate sample products."""
        categories = ['Electronics', 'Fashion', 'Home', 'Sports', 'Books']
        products = []
        for i in range(1, 51):
            products.append({
                'id': i,
                'name': f'Product {i}',
                'category': random.choice(categories),
                'price': round(random.uniform(10, 500), 2),
                'rating': round(random.uniform(3, 5), 1),
                'description': f'High quality product {i} with excellent features'
            })
        return products
    
    def _generate_sample_users(self) -> List[Dict]:
        """Generate sample users."""
        users = []
        for i in range(1, 21):
            users.append({
                'id': i,
                'name': f'User {i}',
                'email': f'user{i}@example.com',
                'preferences': random.sample(range(1, 6), 3)
            })
        return users
    
    def _generate_sample_interactions(self) -> List[Dict]:
        """Generate sample interactions."""
        interactions = []
        for user_id in range(1, 21):
            num_interactions = random.randint(5, 15)
            for _ in range(num_interactions):
                interactions.append({
                    'user_id': user_id,
                    'product_id': random.randint(1, 50),
                    'type': random.choice(['view', 'click', 'add_to_cart', 'purchase']),
                    'timestamp': datetime.now() - timedelta(days=random.randint(0, 30)),
                    'rating': random.choice([None, 3, 4, 5])
                })
        return interactions
    
    def get_recommendations(self, user_id: int, n_recommendations: int = 5) -> List[Dict]:
        """Get recommendations for a user."""
        if user_id > len(self.users):
            return []
        
        # Simple collaborative filtering: recommend products liked by similar users
        recommended = []
        user_interactions = [i for i in self.interactions if i['user_id'] == user_id]
        user_products = {i['product_id'] for i in user_interactions}
        
        for product in self.products:
            if product['id'] not in user_products:
                # Score based on popularity and rating
                score = product['rating'] * random.uniform(0.8, 1.2)
                recommended.append({
                    **product,
                    'score': round(score, 2),
                    'reason': 'Based on user preferences'
                })
        
        # Sort by score and return top N
        recommended.sort(key=lambda x: x['score'], reverse=True)
        return recommended[:n_recommendations]
    
    def get_similar_products(self, product_id: int, n_similar: int = 5) -> List[Dict]:
        """Get products similar to given product."""
        product = next((p for p in self.products if p['id'] == product_id), None)
        if not product:
            return []
        
        # Find products in same category
        similar = [
            p for p in self.products
            if p['category'] == product['category'] and p['id'] != product_id
        ]
        
        return similar[:n_similar]

def main():
    """Run demo mode."""
    print("\n" + "=" * 60)
    print("E-Commerce Recommendation Engine - Demo Mode")
    print("=" * 60 + "\n")
    
    # Initialize engine
    engine = DemoRecommendationEngine()
    
    print("\n" + "-" * 60)
    print("DEMO 1: Get Recommendations for User 1")
    print("-" * 60)
    recs = engine.get_recommendations(user_id=1, n_recommendations=5)
    for i, rec in enumerate(recs, 1):
        print(f"{i}. {rec['name']} ({rec['category']}) - Score: {rec['score']}")
        print(f"   Price: ${rec['price']} | Rating: {rec['rating']}/5")
    
    print("\n" + "-" * 60)
    print("DEMO 2: Get Similar Products to Product 5")
    print("-" * 60)
    similar = engine.get_similar_products(product_id=5, n_similar=3)
    for i, prod in enumerate(similar, 1):
        print(f"{i}. {prod['name']} ({prod['category']}) - ${prod['price']}")
    
    print("\n" + "-" * 60)
    print("DEMO 3: System Statistics")
    print("-" * 60)
    stats = {
        'total_products': len(engine.products),
        'total_users': len(engine.users),
        'total_interactions': len(engine.interactions),
        'avg_user_interactions': len(engine.interactions) / len(engine.users),
        'top_category': max(
            set(p['category'] for p in engine.products),
            key=lambda c: sum(1 for p in engine.products if p['category'] == c)
        )
    }
    for key, value in stats.items():
        if isinstance(value, float):
            print(f"{key}: {value:.2f}")
        else:
            print(f"{key}: {value}")
    
    print("\n" + "=" * 60)
    print("Demo completed successfully!")
    print("\nFor production deployment:")
    print("  1. Install PostgreSQL, MongoDB, Redis")
    print("  2. Update .env with production credentials")
    print("  3. Run: docker-compose up -d")
    print("  4. Access API: http://localhost:8000/docs")
    print("=" * 60 + "\n")

if __name__ == "__main__":
    main()
