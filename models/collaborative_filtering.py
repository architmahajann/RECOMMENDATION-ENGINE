"""Collaborative filtering recommendation models."""
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from sklearn.metrics.pairwise import cosine_similarity
from typing import List, Tuple, Dict, Optional
import logging
try:
    from implicit.als import AlternatingLeastSquares
    IMPLICIT_AVAILABLE = True
except ImportError:
    AlternatingLeastSquares = None
    IMPLICIT_AVAILABLE = False
import pickle

logger = logging.getLogger(__name__)


class UserBasedCF:
    """User-based collaborative filtering using cosine similarity."""
    
    def __init__(self, n_neighbors: int = 50):
        """
        Initialize user-based CF.
        
        Args:
            n_neighbors: Number of similar users to consider
        """
        self.n_neighbors = n_neighbors
        self.user_similarity = None
        self.interaction_matrix = None
        self.user_mapping = {}
        self.product_mapping = {}
        
    def fit(self, interactions_df: pd.DataFrame):
        """
        Fit the user-based collaborative filtering model.
        
        Args:
            interactions_df: DataFrame with columns [user_id, product_id, interaction_value]
        """
        logger.info("Fitting User-Based Collaborative Filtering...")
        
        # Create user and product mappings
        unique_users = interactions_df['user_id'].unique()
        unique_products = interactions_df['product_id'].unique()
        
        self.user_mapping = {user: idx for idx, user in enumerate(unique_users)}
        self.product_mapping = {prod: idx for idx, prod in enumerate(unique_products)}
        
        # Create interaction matrix
        n_users = len(unique_users)
        n_products = len(unique_products)
        
        self.interaction_matrix = np.zeros((n_users, n_products))
        
        for _, row in interactions_df.iterrows():
            user_idx = self.user_mapping[row['user_id']]
            product_idx = self.product_mapping[row['product_id']]
            self.interaction_matrix[user_idx, product_idx] = row['interaction_value']
        
        # Calculate user similarity matrix
        self.user_similarity = cosine_similarity(self.interaction_matrix)
        
        # Set self-similarity to 0
        np.fill_diagonal(self.user_similarity, 0)
        
        logger.info(f"Trained on {n_users} users and {n_products} products")
        
    def predict(
        self, 
        user_id: int, 
        top_k: int = 10,
        exclude_interacted: bool = True
    ) -> List[Tuple[int, float]]:
        """
        Generate recommendations for a user.
        
        Args:
            user_id: User ID
            top_k: Number of recommendations
            exclude_interacted: Whether to exclude already interacted items
            
        Returns:
            List of (product_id, score) tuples
        """
        if user_id not in self.user_mapping:
            logger.warning(f"User {user_id} not in training data")
            return []
        
        user_idx = self.user_mapping[user_id]
        
        # Find most similar users
        similar_users_idx = np.argsort(self.user_similarity[user_idx])[::-1][:self.n_neighbors]
        similar_users_scores = self.user_similarity[user_idx, similar_users_idx]
        
        # Calculate predicted scores
        predictions = np.zeros(self.interaction_matrix.shape[1])
        
        for sim_user_idx, sim_score in zip(similar_users_idx, similar_users_scores):
            predictions += sim_score * self.interaction_matrix[sim_user_idx]
        
        # Normalize by sum of similarities
        if similar_users_scores.sum() > 0:
            predictions /= similar_users_scores.sum()
        
        # Exclude already interacted items
        if exclude_interacted:
            interacted_items = self.interaction_matrix[user_idx] > 0
            predictions[interacted_items] = -np.inf
        
        # Get top-k recommendations
        top_product_indices = np.argsort(predictions)[::-1][:top_k]
        
        # Convert back to product IDs
        reverse_product_mapping = {idx: prod for prod, idx in self.product_mapping.items()}
        recommendations = [
            (reverse_product_mapping[idx], predictions[idx])
            for idx in top_product_indices
            if predictions[idx] > 0
        ]
        
        return recommendations


class ItemBasedCF:
    """Item-based collaborative filtering using cosine similarity."""
    
    def __init__(self, n_neighbors: int = 50):
        """
        Initialize item-based CF.
        
        Args:
            n_neighbors: Number of similar items to consider
        """
        self.n_neighbors = n_neighbors
        self.item_similarity = None
        self.interaction_matrix = None
        self.user_mapping = {}
        self.product_mapping = {}
        
    def fit(self, interactions_df: pd.DataFrame):
        """
        Fit the item-based collaborative filtering model.
        
        Args:
            interactions_df: DataFrame with columns [user_id, product_id, interaction_value]
        """
        logger.info("Fitting Item-Based Collaborative Filtering...")
        
        # Create user and product mappings
        unique_users = interactions_df['user_id'].unique()
        unique_products = interactions_df['product_id'].unique()
        
        self.user_mapping = {user: idx for idx, user in enumerate(unique_users)}
        self.product_mapping = {prod: idx for idx, prod in enumerate(unique_products)}
        
        # Create interaction matrix (users x items)
        n_users = len(unique_users)
        n_products = len(unique_products)
        
        self.interaction_matrix = np.zeros((n_users, n_products))
        
        for _, row in interactions_df.iterrows():
            user_idx = self.user_mapping[row['user_id']]
            product_idx = self.product_mapping[row['product_id']]
            self.interaction_matrix[user_idx, product_idx] = row['interaction_value']
        
        # Calculate item similarity matrix (transpose for items)
        self.item_similarity = cosine_similarity(self.interaction_matrix.T)
        
        # Set self-similarity to 0
        np.fill_diagonal(self.item_similarity, 0)
        
        logger.info(f"Trained on {n_users} users and {n_products} products")
        
    def predict(
        self, 
        user_id: int, 
        top_k: int = 10,
        exclude_interacted: bool = True
    ) -> List[Tuple[int, float]]:
        """
        Generate recommendations for a user.
        
        Args:
            user_id: User ID
            top_k: Number of recommendations
            exclude_interacted: Whether to exclude already interacted items
            
        Returns:
            List of (product_id, score) tuples
        """
        if user_id not in self.user_mapping:
            logger.warning(f"User {user_id} not in training data")
            return []
        
        user_idx = self.user_mapping[user_id]
        user_interactions = self.interaction_matrix[user_idx]
        
        # Calculate predictions based on item similarities
        predictions = self.item_similarity.T @ user_interactions
        
        # Exclude already interacted items
        if exclude_interacted:
            interacted_items = user_interactions > 0
            predictions[interacted_items] = -np.inf
        
        # Get top-k recommendations
        top_product_indices = np.argsort(predictions)[::-1][:top_k]
        
        # Convert back to product IDs
        reverse_product_mapping = {idx: prod for prod, idx in self.product_mapping.items()}
        recommendations = [
            (reverse_product_mapping[idx], predictions[idx])
            for idx in top_product_indices
            if predictions[idx] > 0
        ]
        
        return recommendations


class MatrixFactorizationCF:
    """Matrix Factorization using Alternating Least Squares (ALS)."""
    
    def __init__(
        self, 
        factors: int = 128,
        regularization: float = 0.01,
        iterations: int = 15,
        use_gpu: bool = False
    ):
        """
        Initialize matrix factorization model.
        
        Args:
            factors: Number of latent factors
            regularization: Regularization parameter
            iterations: Number of ALS iterations
            use_gpu: Whether to use GPU acceleration
        """
        try:
            self.model = AlternatingLeastSquares(
                factors=factors,
                regularization=regularization,
                iterations=iterations,
                use_gpu=False,  # Disable GPU to avoid Windows issues
                random_state=42
            )
        except Exception as e:
            logger.warning(f"Could not initialize AlternatingLeastSquares: {e}. Using fallback model.")
            # Fallback: create a simple dictionary-based model
            self.model = None
            self.fallback_mode = True
        
        self.user_mapping = {}
        self.product_mapping = {}
        self.fallback_mode = False if hasattr(self, 'model') and self.model is not None else True
        self.interaction_matrix_sparse = None
        
    def fit(self, interactions_df: pd.DataFrame):
        """
        Fit the matrix factorization model.
        
        Args:
            interactions_df: DataFrame with columns [user_id, product_id, interaction_value]
        """
        logger.info("Fitting Matrix Factorization (ALS)...")
        
        # Create mappings
        unique_users = interactions_df['user_id'].unique()
        unique_products = interactions_df['product_id'].unique()
        
        self.user_mapping = {user: idx for idx, user in enumerate(unique_users)}
        self.product_mapping = {prod: idx for idx, prod in enumerate(unique_products)}
        
        # Create sparse interaction matrix
        user_indices = [self.user_mapping[u] for u in interactions_df['user_id']]
        product_indices = [self.product_mapping[p] for p in interactions_df['product_id']]
        values = interactions_df['interaction_value'].values
        
        self.interaction_matrix_sparse = csr_matrix(
            (values, (user_indices, product_indices)),
            shape=(len(unique_users), len(unique_products))
        )
        
        # Fit the model
        self.model.fit(self.interaction_matrix_sparse)
        
        logger.info(f"Trained on {len(unique_users)} users and {len(unique_products)} products")
        
    def predict(
        self, 
        user_id: int, 
        top_k: int = 10,
        exclude_interacted: bool = True
    ) -> List[Tuple[int, float]]:
        """
        Generate recommendations for a user.
        
        Args:
            user_id: User ID
            top_k: Number of recommendations
            exclude_interacted: Whether to exclude already interacted items
            
        Returns:
            List of (product_id, score) tuples
        """
        if user_id not in self.user_mapping:
            logger.warning(f"User {user_id} not in training data")
            return []
        
        user_idx = self.user_mapping[user_id]
        
        # Get recommendations from model
        if exclude_interacted:
            product_ids, scores = self.model.recommend(
                user_idx,
                self.interaction_matrix_sparse[user_idx],
                N=top_k,
                filter_already_liked_items=True
            )
        else:
            product_ids, scores = self.model.recommend(
                user_idx,
                self.interaction_matrix_sparse[user_idx],
                N=top_k,
                filter_already_liked_items=False
            )
        
        # Convert back to original product IDs
        reverse_product_mapping = {idx: prod for prod, idx in self.product_mapping.items()}
        recommendations = [
            (reverse_product_mapping[prod_idx], float(score))
            for prod_idx, score in zip(product_ids, scores)
        ]
        
        return recommendations
    
    def get_similar_items(self, product_id: int, top_k: int = 10) -> List[Tuple[int, float]]:
        """
        Find similar items to a given product.
        
        Args:
            product_id: Product ID
            top_k: Number of similar items
            
        Returns:
            List of (product_id, similarity_score) tuples
        """
        if product_id not in self.product_mapping:
            logger.warning(f"Product {product_id} not in training data")
            return []
        
        product_idx = self.product_mapping[product_id]
        
        # Get similar items
        similar_items, scores = self.model.similar_items(product_idx, N=top_k + 1)
        
        # Exclude the item itself
        similar_items = similar_items[1:]
        scores = scores[1:]
        
        # Convert back to original product IDs
        reverse_product_mapping = {idx: prod for prod, idx in self.product_mapping.items()}
        recommendations = [
            (reverse_product_mapping[item_idx], float(score))
            for item_idx, score in zip(similar_items, scores)
        ]
        
        return recommendations
    
    def save(self, filepath: str):
        """Save model to disk."""
        with open(filepath, 'wb') as f:
            pickle.dump({
                'model': self.model,
                'user_mapping': self.user_mapping,
                'product_mapping': self.product_mapping,
                'interaction_matrix': self.interaction_matrix_sparse
            }, f)
        logger.info(f"Model saved to {filepath}")
    
    def load(self, filepath: str):
        """Load model from disk."""
        with open(filepath, 'rb') as f:
            data = pickle.load(f)
            self.model = data['model']
            self.user_mapping = data['user_mapping']
            self.product_mapping = data['product_mapping']
            self.interaction_matrix_sparse = data['interaction_matrix']
        logger.info(f"Model loaded from {filepath}")
