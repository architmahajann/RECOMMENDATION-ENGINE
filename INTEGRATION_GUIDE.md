"""
Integration Examples for Different Platforms
"""

# ============ 1. E-COMMERCE PLATFORM ============

# Example: WooCommerce/Shopify Integration
class ShopifyRecommendationIntegration:
    """
    How a Shopify store can use the recommendation engine
    """
    def __init__(self, api_url, shopify_token):
        from client_sdk import RecommendationEngineClient
        self.rec_client = RecommendationEngineClient(api_url)
        self.shopify_token = shopify_token
    
    def get_product_recommendations_for_customer(self, customer_id: int):
        """Get recommendations for a customer and display on product page"""
        # Get recommendations from engine
        recommendations = self.rec_client.get_recommendations(
            user_id=customer_id,
            num_recommendations=5
        )
        
        # Format for Shopify
        products_data = [
            {
                'id': rec.product_id,
                'name': rec.product_name,
                'score': rec.score
            }
            for rec in recommendations
        ]
        
        return products_data
    
    def track_purchase_feedback(self, customer_id: int, product_id: int):
        """Track when customer purchases a recommended product"""
        self.rec_client.submit_feedback(
            user_id=customer_id,
            product_id=product_id,
            feedback_type='loved',
            feedback_text='Customer purchased this product'
        )


# ============ 2. STREAMING PLATFORM (Netflix-like) ============

class StreamingPlatformIntegration:
    """
    How a video streaming platform can use the recommendation engine
    """
    def __init__(self, api_url):
        from client_sdk import RecommendationEngineClient
        self.rec_client = RecommendationEngineClient(api_url)
    
    def get_content_recommendations(self, user_id: int, num_recommendations: int = 10):
        """Get personalized content recommendations"""
        recommendations = self.rec_client.get_recommendations(
            user_id=user_id,
            num_recommendations=num_recommendations
        )
        
        # Map product_id to content_id (movies/shows)
        content_list = [
            {
                'content_id': rec.product_id,
                'title': rec.product_name,
                'description': rec.description,
                'relevance_score': rec.score
            }
            for rec in recommendations
        ]
        
        return content_list
    
    def track_watch_time(self, user_id: int, product_id: int, watch_time_seconds: int):
        """Track user engagement with recommended content"""
        self.rec_client.submit_feedback(
            user_id=user_id,
            product_id=product_id,
            feedback_type='relevant' if watch_time_seconds > 300 else 'irrelevant',
            feedback_text=f'Watched for {watch_time_seconds} seconds'
        )


# ============ 3. SOCIAL MEDIA PLATFORM ============

class SocialMediaIntegration:
    """
    How a social media platform can recommend content/people
    """
    def __init__(self, api_url):
        from client_sdk import RecommendationEngineClient
        self.rec_client = RecommendationEngineClient(api_url)
    
    def get_feed_recommendations(self, user_id: int):
        """Get personalized feed for user"""
        recommendations = self.rec_client.get_recommendations(
            user_id=user_id,
            num_recommendations=20
        )
        
        return [
            {
                'post_id': rec.product_id,
                'author': rec.product_name,
                'priority': rec.score
            }
            for rec in recommendations
        ]
    
    def track_engagement(self, user_id: int, post_id: int, engagement_type: str):
        """Track likes, comments, shares"""
        feedback_type_map = {
            'like': 'loved',
            'comment': 'relevant',
            'share': 'loved',
            'skip': 'irrelevant'
        }
        
        self.rec_client.submit_feedback(
            user_id=user_id,
            product_id=post_id,
            feedback_type=feedback_type_map.get(engagement_type, 'relevant'),
            rating=5 if engagement_type == 'like' else None
        )


# ============ 4. REST API CALL EXAMPLES ============

"""
Direct REST API calls from any language
"""

# CURL Examples (for any platform)
CURL_EXAMPLES = """
# Get Token
curl -X POST http://localhost:8000/token \\
  -H "Content-Type: application/x-www-form-urlencoded" \\
  -d "username=sam&password=pass12345"

# Get Recommendations (replace TOKEN with actual token)
curl -X POST http://localhost:8000/recommendations \\
  -H "Authorization: Bearer TOKEN" \\
  -H "Content-Type: application/json" \\
  -d '{
    "user_id": 1,
    "num_recommendations": 5,
    "exclude_purchased": false
  }'

# Submit Feedback
curl -X POST http://localhost:8000/feedback \\
  -H "Authorization: Bearer TOKEN" \\
  -H "Content-Type: application/json" \\
  -d '{
    "product_id": 1,
    "feedback_type": "loved",
    "rating": 5,
    "feedback_text": "Great product!"
  }'

# Create A/B Test
curl -X POST http://localhost:8000/ab-tests \\
  -H "Authorization: Bearer TOKEN" \\
  -H "Content-Type: application/json" \\
  -d '{
    "test_name": "test-v1",
    "variant_a": "collaborative",
    "variant_b": "hybrid",
    "description": "Compare algorithms"
  }'
"""

# JavaScript/Node.js Example
JAVASCRIPT_EXAMPLE = """
// Install: npm install axios

const axios = require('axios');

class RecommendationClient {
  constructor(baseUrl) {
    this.baseUrl = baseUrl;
    this.token = null;
  }
  
  async authenticate(username, password) {
    const response = await axios.post(`${this.baseUrl}/token`, 
      `username=${username}&password=${password}`,
      { headers: { 'Content-Type': 'application/x-www-form-urlencoded' } }
    );
    this.token = response.data.access_token;
    return this.token;
  }
  
  async getRecommendations(userId, numRecs = 5) {
    const response = await axios.post(
      `${this.baseUrl}/recommendations`,
      { user_id: userId, num_recommendations: numRecs },
      { headers: { Authorization: `Bearer ${this.token}` } }
    );
    return response.data.recommendations;
  }
  
  async submitFeedback(productId, feedbackType, rating = null, text = null) {
    return await axios.post(
      `${this.baseUrl}/feedback`,
      { 
        product_id: productId, 
        feedback_type: feedbackType,
        rating: rating,
        feedback_text: text
      },
      { headers: { Authorization: `Bearer ${this.token}` } }
    );
  }
}

// Usage
const client = new RecommendationClient('http://localhost:8000');
await client.authenticate('sam', 'pass12345');
const recs = await client.getRecommendations(1, 5);
console.log(recs);
"""

# Python Direct Usage
PYTHON_DIRECT_EXAMPLE = """
from client_sdk import RecommendationEngineClient

# Initialize
client = RecommendationEngineClient('http://localhost:8000')
client.authenticate('sam', 'pass12345')

# Get recommendations
recommendations = client.get_recommendations(user_id=1, num_recommendations=5)

# Use them
for rec in recommendations:
    print(f"{rec.product_name}: {rec.score*100:.1f}%")

# Submit feedback
client.submit_feedback(
    user_id=1,
    product_id=rec.product_id,
    feedback_type='loved',
    rating=5
)
"""

print("Integration Examples Ready!")
print("See above for different platform examples")
