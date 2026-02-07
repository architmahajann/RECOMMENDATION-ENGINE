"""Unit tests for recommendation models."""
import pytest
import numpy as np
import pandas as pd
from models.collaborative_filtering import UserBasedCF, ItemBasedCF, MatrixFactorizationCF
from models.content_based import ContentBasedRecommender
from models.deep_learning import DeepRecommender
from models.hybrid_recommender import HybridRecommender


@pytest.fixture
def sample_interactions():
    """Create sample interaction data."""
    np.random.seed(42)
    
    data = {
        'user_id': np.random.randint(1, 51, 500),
        'product_id': np.random.randint(1, 101, 500),
        'interaction_value': np.random.uniform(1, 5, 500),
        'timestamp': pd.date_range('2025-01-01', periods=500, freq='H')
    }
    
    return pd.DataFrame(data)


@pytest.fixture
def sample_products():
    """Create sample product data."""
    products = []
    categories = ['Electronics', 'Clothing', 'Books', 'Home']
    brands = ['BrandA', 'BrandB', 'BrandC']
    
    for i in range(1, 101):
        products.append({
            'id': i,
            'product_id': f'PROD-{i:03d}',
            'name': f'Product {i}',
            'description': f'This is product {i} with various features',
            'category': np.random.choice(categories),
            'brand': np.random.choice(brands),
            'price': np.random.uniform(10, 1000)
        })
    
    return pd.DataFrame(products)


class TestUserBasedCF:
    """Test User-Based Collaborative Filtering."""
    
    def test_fit(self, sample_interactions):
        """Test model fitting."""
        model = UserBasedCF(n_neighbors=10)
        model.fit(sample_interactions)
        
        assert model.user_similarity is not None
        assert model.interaction_matrix is not None
        assert len(model.user_mapping) > 0
        assert len(model.product_mapping) > 0
    
    def test_predict(self, sample_interactions):
        """Test recommendation generation."""
        model = UserBasedCF(n_neighbors=10)
        model.fit(sample_interactions)
        
        user_id = sample_interactions['user_id'].iloc[0]
        recommendations = model.predict(user_id, top_k=5)
        
        assert len(recommendations) <= 5
        assert all(isinstance(rec, tuple) for rec in recommendations)
        assert all(len(rec) == 2 for rec in recommendations)
    
    def test_unknown_user(self, sample_interactions):
        """Test prediction for unknown user."""
        model = UserBasedCF(n_neighbors=10)
        model.fit(sample_interactions)
        
        recommendations = model.predict(user_id=9999, top_k=5)
        assert recommendations == []


class TestItemBasedCF:
    """Test Item-Based Collaborative Filtering."""
    
    def test_fit(self, sample_interactions):
        """Test model fitting."""
        model = ItemBasedCF(n_neighbors=10)
        model.fit(sample_interactions)
        
        assert model.item_similarity is not None
        assert model.interaction_matrix is not None
    
    def test_predict(self, sample_interactions):
        """Test recommendation generation."""
        model = ItemBasedCF(n_neighbors=10)
        model.fit(sample_interactions)
        
        user_id = sample_interactions['user_id'].iloc[0]
        recommendations = model.predict(user_id, top_k=5)
        
        assert len(recommendations) <= 5


class TestMatrixFactorizationCF:
    """Test Matrix Factorization Collaborative Filtering."""
    
    def test_fit(self, sample_interactions):
        """Test model fitting."""
        model = MatrixFactorizationCF(factors=32, iterations=5)
        model.fit(sample_interactions)
        
        assert model.model is not None
        assert model.interaction_matrix_sparse is not None
    
    def test_predict(self, sample_interactions):
        """Test recommendation generation."""
        model = MatrixFactorizationCF(factors=32, iterations=5)
        model.fit(sample_interactions)
        
        user_id = sample_interactions['user_id'].iloc[0]
        recommendations = model.predict(user_id, top_k=5)
        
        assert len(recommendations) <= 5
        assert all(score >= 0 for _, score in recommendations)
    
    def test_similar_items(self, sample_interactions):
        """Test similar items functionality."""
        model = MatrixFactorizationCF(factors=32, iterations=5)
        model.fit(sample_interactions)
        
        product_id = sample_interactions['product_id'].iloc[0]
        similar = model.get_similar_items(product_id, top_k=5)
        
        assert len(similar) <= 5


class TestContentBasedRecommender:
    """Test Content-Based Recommender."""
    
    def test_fit(self, sample_products):
        """Test model fitting."""
        model = ContentBasedRecommender(use_embeddings=False)
        model.fit(sample_products)
        
        assert model.product_features_tfidf is not None
        assert len(model.product_mapping) == len(sample_products)
    
    def test_similar_products_tfidf(self, sample_products):
        """Test similar products using TF-IDF."""
        model = ContentBasedRecommender(use_embeddings=False)
        model.fit(sample_products)
        
        product_id = sample_products['id'].iloc[0]
        similar = model.get_similar_products_tfidf(product_id, top_k=5)
        
        assert len(similar) <= 5
        assert all(0 <= score <= 1 for _, score in similar)
    
    def test_recommend_for_user(self, sample_products):
        """Test user recommendations."""
        model = ContentBasedRecommender(use_embeddings=False)
        model.fit(sample_products)
        
        user_interactions = [1, 2, 3]
        recommendations = model.recommend_for_user(
            user_interactions,
            top_k=5,
            use_embeddings=False
        )
        
        assert len(recommendations) <= 5
    
    def test_get_keywords(self, sample_products):
        """Test keyword extraction."""
        model = ContentBasedRecommender(use_embeddings=False)
        model.fit(sample_products)
        
        product_id = sample_products['id'].iloc[0]
        keywords = model.get_product_keywords(product_id, top_n=5)
        
        assert len(keywords) <= 5


class TestDeepRecommender:
    """Test Deep Learning Recommender."""
    
    def test_prepare_data(self, sample_interactions):
        """Test data preparation."""
        model = DeepRecommender(embedding_dim=32, epochs=2)
        train_data, val_data = model.prepare_data(sample_interactions)
        
        assert len(train_data) == 2
        assert len(val_data) == 2
        assert model.num_users > 0
        assert model.num_items > 0
    
    def test_build_model(self, sample_interactions):
        """Test model building."""
        model = DeepRecommender(embedding_dim=32, epochs=2)
        model.prepare_data(sample_interactions)
        model.build_model()
        
        assert model.model is not None
    
    @pytest.mark.slow
    def test_fit(self, sample_interactions):
        """Test model training."""
        model = DeepRecommender(embedding_dim=32, epochs=2, batch_size=32)
        model.fit(sample_interactions, validation_split=0.2)
        
        assert model.model is not None
    
    @pytest.mark.slow
    def test_predict(self, sample_interactions):
        """Test prediction."""
        model = DeepRecommender(embedding_dim=32, epochs=2, batch_size=32)
        model.fit(sample_interactions, validation_split=0.2)
        
        user_id = sample_interactions['user_id'].iloc[0]
        recommendations = model.predict(user_id, top_k=5)
        
        assert len(recommendations) <= 5


class TestHybridRecommender:
    """Test Hybrid Recommender."""
    
    def test_initialization(self):
        """Test hybrid recommender initialization."""
        model = HybridRecommender(
            collaborative_weight=0.3,
            content_weight=0.3,
            deep_learning_weight=0.4
        )
        
        # Weights should be normalized
        total = model.collaborative_weight + model.content_weight + model.deep_learning_weight
        assert abs(total - 1.0) < 1e-6
    
    def test_update_weights(self):
        """Test weight updating."""
        model = HybridRecommender()
        model.update_weights(0.5, 0.3, 0.2)
        
        total = model.collaborative_weight + model.content_weight + model.deep_learning_weight
        assert abs(total - 1.0) < 1e-6
    
    @pytest.mark.slow
    def test_fit(self, sample_interactions, sample_products):
        """Test hybrid model training."""
        model = HybridRecommender()
        model.fit(
            interactions_df=sample_interactions,
            products_df=sample_products,
            train_all=False,
            train_collaborative=True,
            train_content=True,
            train_deep_learning=False  # Skip DL for speed
        )
        
        assert model.is_trained['collaborative']
        assert model.is_trained['content']


class TestEvaluationMetrics:
    """Test evaluation metrics."""
    
    def test_precision_at_k(self):
        """Test Precision@K calculation."""
        from evaluation.metrics import RecommendationMetrics
        
        recommended = [1, 2, 3, 4, 5]
        relevant = [2, 4, 6, 8]
        
        precision = RecommendationMetrics.precision_at_k(recommended, relevant, k=5)
        assert 0 <= precision <= 1
        assert precision == 2/5  # 2 hits out of 5 recommendations
    
    def test_recall_at_k(self):
        """Test Recall@K calculation."""
        from evaluation.metrics import RecommendationMetrics
        
        recommended = [1, 2, 3, 4, 5]
        relevant = [2, 4, 6, 8]
        
        recall = RecommendationMetrics.recall_at_k(recommended, relevant, k=5)
        assert 0 <= recall <= 1
        assert recall == 2/4  # 2 hits out of 4 relevant
    
    def test_ndcg_at_k(self):
        """Test NDCG@K calculation."""
        from evaluation.metrics import RecommendationMetrics
        
        recommended = [1, 2, 3, 4, 5]
        relevant = [2, 4, 6, 8]
        
        ndcg = RecommendationMetrics.ndcg_at_k(recommended, relevant, k=5)
        assert 0 <= ndcg <= 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
