"""
Recommendation Engine Client SDK
Allows other platforms to easily integrate with the recommendation engine
"""

import requests
import json
from typing import List, Dict, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Recommendation:
    product_id: int
    product_name: str
    description: str
    score: float
    category: Optional[str] = None


@dataclass
class TestMetrics:
    test_id: int
    test_name: str
    variant_a: str
    variant_b: str
    variant_a_ctr: float
    variant_b_ctr: float
    status: str


class RecommendationEngineClient:
    """
    Python client for the Recommendation Engine API
    
    Usage:
        client = RecommendationEngineClient('http://localhost:8000', token='your-jwt-token')
        recommendations = client.get_recommendations(user_id=1, num_recommendations=5)
    """
    
    def __init__(self, base_url: str, token: Optional[str] = None, api_key: Optional[str] = None):
        """
        Initialize the client
        
        Args:
            base_url: API endpoint (e.g., 'http://localhost:8000')
            token: JWT token for authentication
            api_key: Alternative API key authentication
        """
        self.base_url = base_url.rstrip('/')
        self.token = token
        self.api_key = api_key
        self.session = requests.Session()
        self._setup_headers()
    
    def _setup_headers(self) -> Dict:
        """Setup request headers"""
        headers = {'Content-Type': 'application/json'}
        if self.token:
            headers['Authorization'] = f'Bearer {self.token}'
        if self.api_key:
            headers['X-API-Key'] = self.api_key
        return headers
    
    def authenticate(self, username: str, password: str) -> str:
        """
        Authenticate and get JWT token
        
        Args:
            username: User username
            password: User password
            
        Returns:
            JWT token
        """
        response = requests.post(
            f'{self.base_url}/token',
            headers={'Content-Type': 'application/x-www-form-urlencoded'},
            data={'username': username, 'password': password}
        )
        response.raise_for_status()
        self.token = response.json()['access_token']
        self._setup_headers()
        return self.token
    
    def get_recommendations(
        self,
        user_id: int,
        num_recommendations: int = 5,
        exclude_purchased: bool = False
    ) -> List[Recommendation]:
        """
        Get personalized recommendations for a user
        
        Args:
            user_id: User ID
            num_recommendations: Number of recommendations to return
            exclude_purchased: Whether to exclude already purchased items
            
        Returns:
            List of Recommendation objects
        """
        response = requests.post(
            f'{self.base_url}/recommendations',
            headers=self._setup_headers(),
            json={
                'user_id': user_id,
                'num_recommendations': num_recommendations,
                'exclude_purchased': exclude_purchased
            }
        )
        response.raise_for_status()
        data = response.json()
        
        return [Recommendation(**rec) for rec in data['recommendations']]
    
    def submit_feedback(
        self,
        user_id: int,
        product_id: int,
        feedback_type: str,
        rating: Optional[int] = None,
        feedback_text: Optional[str] = None
    ) -> Dict:
        """
        Submit user feedback for a product
        
        Args:
            user_id: User ID
            product_id: Product ID
            feedback_type: Type of feedback (relevant, irrelevant, loved, hated)
            rating: Optional rating (1-5)
            feedback_text: Optional text feedback
            
        Returns:
            Feedback submission response
        """
        response = requests.post(
            f'{self.base_url}/feedback',
            headers=self._setup_headers(),
            json={
                'product_id': product_id,
                'feedback_type': feedback_type,
                'rating': rating,
                'feedback_text': feedback_text
            }
        )
        response.raise_for_status()
        return response.json()
    
    def create_ab_test(
        self,
        test_name: str,
        variant_a: str,
        variant_b: str,
        description: Optional[str] = None
    ) -> Dict:
        """
        Create a new A/B test
        
        Args:
            test_name: Name of the test
            variant_a: Name of variant A algorithm
            variant_b: Name of variant B algorithm
            description: Test description
            
        Returns:
            Created test data
        """
        response = requests.post(
            f'{self.base_url}/ab-tests',
            headers=self._setup_headers(),
            json={
                'test_name': test_name,
                'variant_a': variant_a,
                'variant_b': variant_b,
                'description': description
            }
        )
        response.raise_for_status()
        return response.json()
    
    def get_ab_test_metrics(self, test_id: int) -> TestMetrics:
        """
        Get metrics for an A/B test
        
        Args:
            test_id: Test ID
            
        Returns:
            TestMetrics object
        """
        response = requests.get(
            f'{self.base_url}/ab-tests/{test_id}',
            headers=self._setup_headers()
        )
        response.raise_for_status()
        data = response.json()
        return TestMetrics(**data)
    
    def record_ab_test_result(
        self,
        test_id: int,
        product_id: int,
        variant: str,
        clicked: bool = False,
        purchased: bool = False,
        dwell_time: int = 0
    ) -> Dict:
        """
        Record an interaction result for an A/B test
        
        Args:
            test_id: Test ID
            product_id: Product ID
            variant: Variant letter ('A' or 'B')
            clicked: Whether user clicked the product
            purchased: Whether user purchased
            dwell_time: Time spent viewing (seconds)
            
        Returns:
            Result recording response
        """
        response = requests.post(
            f'{self.base_url}/ab-tests/{test_id}/results',
            headers=self._setup_headers(),
            json={
                'test_id': test_id,
                'product_id': product_id,
                'variant': variant,
                'clicked': clicked,
                'purchased': purchased,
                'dwell_time': dwell_time
            }
        )
        response.raise_for_status()
        return response.json()
    
    def get_analytics(self, user_id: int) -> Dict:
        """
        Get analytics for a user
        
        Args:
            user_id: User ID
            
        Returns:
            Analytics data
        """
        response = requests.get(
            f'{self.base_url}/feedback/analytics/{user_id}',
            headers=self._setup_headers()
        )
        response.raise_for_status()
        return response.json()
    
    def health_check(self) -> bool:
        """Check if API is healthy"""
        try:
            response = requests.get(f'{self.base_url}/health', timeout=5)
            return response.status_code == 200
        except:
            return False


# Example usage for other platforms
if __name__ == '__main__':
    # Initialize client
    client = RecommendationEngineClient('http://localhost:8000')
    
    # Authenticate
    token = client.authenticate('sam', 'pass12345')
    print(f"✓ Authenticated with token: {token[:20]}...")
    
    # Get recommendations
    recs = client.get_recommendations(user_id=1, num_recommendations=5)
    print(f"\n✓ Got {len(recs)} recommendations:")
    for i, rec in enumerate(recs, 1):
        print(f"  {i}. {rec.product_name} - Score: {rec.score*100:.1f}%")
    
    # Submit feedback
    feedback = client.submit_feedback(
        user_id=1,
        product_id=1,
        feedback_type='loved',
        rating=5,
        feedback_text='Great product!'
    )
    print(f"\n✓ Feedback submitted: {feedback}")
    
    # Create A/B test
    test = client.create_ab_test(
        test_name='algo-comparison-v1',
        variant_a='collaborative',
        variant_b='hybrid',
        description='Compare CF vs Hybrid algorithms'
    )
    print(f"\n✓ A/B test created: {test}")
    
    # Get test metrics
    metrics = client.get_ab_test_metrics(test_id=1)
    print(f"\n✓ Test metrics:")
    print(f"  Variant A CTR: {metrics.variant_a_ctr*100:.1f}%")
    print(f"  Variant B CTR: {metrics.variant_b_ctr*100:.1f}%")
