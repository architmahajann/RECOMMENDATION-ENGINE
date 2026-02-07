"""Hybrid recommendation engine combining multiple models."""
import numpy as np
import pandas as pd
from typing import List, Tuple, Dict, Optional
import logging
from models.collaborative_filtering import MatrixFactorizationCF
from models.content_based import ContentBasedRecommender
from models.deep_learning import DeepRecommender
from config import settings

logger = logging.getLogger(__name__)


class HybridRecommender:
    """
    Hybrid recommendation engine that combines:
    - Collaborative filtering (Matrix Factorization)
    - Content-based filtering (NLP)
    - Deep learning (NCF)
    """
    
    def __init__(
        self,
        collaborative_weight: float = None,
        content_weight: float = None,
        deep_learning_weight: float = None,
        use_learned_weights: bool = False
    ):
        """
        Initialize hybrid recommender.
        
        Args:
            collaborative_weight: Weight for collaborative filtering
            content_weight: Weight for content-based filtering
            deep_learning_weight: Weight for deep learning model
            use_learned_weights: Whether to learn optimal weights
        """
        # Load weights from config or use defaults
        self.collaborative_weight = collaborative_weight or settings.COLLABORATIVE_WEIGHT
        self.content_weight = content_weight or settings.CONTENT_WEIGHT
        self.deep_learning_weight = deep_learning_weight or settings.DEEP_LEARNING_WEIGHT
        
        # Normalize weights
        total = self.collaborative_weight + self.content_weight + self.deep_learning_weight
        self.collaborative_weight /= total
        self.content_weight /= total
        self.deep_learning_weight /= total
        
        self.use_learned_weights = use_learned_weights
        
        # Initialize models
        self.collaborative_model = MatrixFactorizationCF(
            factors=settings.EMBEDDING_DIM,
            iterations=15
        )
        self.content_model = ContentBasedRecommender(use_embeddings=True)
        self.deep_model = DeepRecommender(
            embedding_dim=settings.EMBEDDING_DIM,
            learning_rate=settings.LEARNING_RATE,
            batch_size=settings.BATCH_SIZE,
            epochs=settings.EPOCHS
        )
        
        self.is_trained = {
            'collaborative': False,
            'content': False,
            'deep_learning': False
        }
        
        logger.info(
            f"Hybrid recommender initialized with weights: "
            f"CF={self.collaborative_weight:.2f}, "
            f"CB={self.content_weight:.2f}, "
            f"DL={self.deep_learning_weight:.2f}"
        )
    
    def fit(
        self,
        interactions_df: pd.DataFrame,
        products_df: pd.DataFrame,
        train_all: bool = True,
        train_collaborative: bool = True,
        train_content: bool = True,
        train_deep_learning: bool = True
    ):
        """
        Train all models in the hybrid system.
        
        Args:
            interactions_df: User-product interactions
            products_df: Product information
            train_all: Train all models
            train_collaborative: Train collaborative filtering
            train_content: Train content-based filtering
            train_deep_learning: Train deep learning model
        """
        logger.info("Training hybrid recommendation system...")
        
        # Train collaborative filtering
        if train_all or train_collaborative:
            logger.info("Training collaborative filtering model...")
            try:
                self.collaborative_model.fit(interactions_df)
                self.is_trained['collaborative'] = True
                logger.info("✓ Collaborative filtering trained")
            except Exception as e:
                logger.error(f"Failed to train collaborative filtering: {e}")
        
        # Train content-based filtering
        if train_all or train_content:
            logger.info("Training content-based filtering model...")
            try:
                self.content_model.fit(products_df)
                self.is_trained['content'] = True
                logger.info("✓ Content-based filtering trained")
            except Exception as e:
                logger.error(f"Failed to train content-based filtering: {e}")
        
        # Train deep learning model
        if train_all or train_deep_learning:
            logger.info("Training deep learning model...")
            try:
                self.deep_model.fit(interactions_df)
                self.is_trained['deep_learning'] = True
                logger.info("✓ Deep learning model trained")
            except Exception as e:
                logger.error(f"Failed to train deep learning model: {e}")
        
        logger.info("Hybrid system training completed")
    
    def predict(
        self,
        user_id: int,
        top_k: int = 10,
        exclude_interacted: bool = True,
        user_interactions: Optional[List[int]] = None,
        return_scores: bool = False
    ) -> List[Tuple[int, float]]:
        """
        Generate hybrid recommendations for a user.
        
        Args:
            user_id: User ID
            top_k: Number of recommendations
            exclude_interacted: Whether to exclude already interacted items
            user_interactions: List of product IDs user has interacted with
            return_scores: Whether to return individual model scores
            
        Returns:
            List of (product_id, combined_score) tuples
        """
        recommendations = {}
        
        # Get recommendations from collaborative filtering
        if self.is_trained['collaborative']:
            try:
                cf_recs = self.collaborative_model.predict(
                    user_id,
                    top_k=top_k * 3,
                    exclude_interacted=exclude_interacted
                )
                for product_id, score in cf_recs:
                    if product_id not in recommendations:
                        recommendations[product_id] = {
                            'collaborative': 0.0,
                            'content': 0.0,
                            'deep_learning': 0.0
                        }
                    recommendations[product_id]['collaborative'] = score
            except Exception as e:
                logger.warning(f"Collaborative filtering failed: {e}")
        
        # Get recommendations from content-based filtering
        if self.is_trained['content'] and user_interactions:
            try:
                cb_recs = self.content_model.recommend_for_user(
                    user_interactions,
                    top_k=top_k * 3,
                    use_embeddings=True
                )
                for product_id, score in cb_recs:
                    if product_id not in recommendations:
                        recommendations[product_id] = {
                            'collaborative': 0.0,
                            'content': 0.0,
                            'deep_learning': 0.0
                        }
                    recommendations[product_id]['content'] = score
            except Exception as e:
                logger.warning(f"Content-based filtering failed: {e}")
        
        # Get recommendations from deep learning
        if self.is_trained['deep_learning']:
            try:
                dl_recs = self.deep_model.predict(
                    user_id,
                    top_k=top_k * 3,
                    exclude_interacted=user_interactions if exclude_interacted else None
                )
                for product_id, score in dl_recs:
                    if product_id not in recommendations:
                        recommendations[product_id] = {
                            'collaborative': 0.0,
                            'content': 0.0,
                            'deep_learning': 0.0
                        }
                    recommendations[product_id]['deep_learning'] = score
            except Exception as e:
                logger.warning(f"Deep learning model failed: {e}")
        
        if not recommendations:
            logger.warning(f"No recommendations generated for user {user_id}")
            return []
        
        # Normalize scores for each model
        for model_type in ['collaborative', 'content', 'deep_learning']:
            scores = [rec[model_type] for rec in recommendations.values()]
            if max(scores) > 0:
                max_score = max(scores)
                for product_id in recommendations:
                    recommendations[product_id][model_type] /= max_score
        
        # Calculate combined scores
        combined_recommendations = []
        for product_id, scores in recommendations.items():
            combined_score = (
                self.collaborative_weight * scores['collaborative'] +
                self.content_weight * scores['content'] +
                self.deep_learning_weight * scores['deep_learning']
            )
            
            if return_scores:
                combined_recommendations.append((
                    product_id,
                    combined_score,
                    scores
                ))
            else:
                combined_recommendations.append((product_id, combined_score))
        
        # Sort by combined score and return top-k
        combined_recommendations.sort(key=lambda x: x[1], reverse=True)
        
        return combined_recommendations[:top_k]
    
    def predict_with_explanation(
        self,
        user_id: int,
        top_k: int = 10,
        user_interactions: Optional[List[int]] = None
    ) -> List[Dict]:
        """
        Generate recommendations with explanations.
        
        Args:
            user_id: User ID
            top_k: Number of recommendations
            user_interactions: User's interaction history
            
        Returns:
            List of recommendation dictionaries with explanations
        """
        recommendations = self.predict(
            user_id,
            top_k,
            user_interactions=user_interactions,
            return_scores=True
        )
        
        explained_recs = []
        for product_id, combined_score, individual_scores in recommendations:
            # Determine primary reason
            max_score_type = max(
                individual_scores.items(),
                key=lambda x: x[1]
            )[0]
            
            explanations = {
                'collaborative': "Users with similar preferences also liked this",
                'content': "Based on products you've shown interest in",
                'deep_learning': "Personalized recommendation based on your activity patterns"
            }
            
            explanation = explanations.get(max_score_type, "Recommended for you")
            
            explained_recs.append({
                'product_id': product_id,
                'score': combined_score,
                'explanation': explanation,
                'model_scores': individual_scores
            })
        
        return explained_recs
    
    def get_similar_items(
        self,
        product_id: int,
        top_k: int = 10,
        method: str = 'hybrid'
    ) -> List[Tuple[int, float]]:
        """
        Find similar items using specified method.
        
        Args:
            product_id: Product ID
            top_k: Number of similar items
            method: Method to use ('collaborative', 'content', 'hybrid')
            
        Returns:
            List of (product_id, similarity_score) tuples
        """
        if method == 'collaborative' and self.is_trained['collaborative']:
            return self.collaborative_model.get_similar_items(product_id, top_k)
        
        elif method == 'content' and self.is_trained['content']:
            return self.content_model.get_similar_products_embeddings(product_id, top_k)
        
        elif method == 'hybrid':
            similar_items = {}
            
            # Get from collaborative
            if self.is_trained['collaborative']:
                cf_similar = self.collaborative_model.get_similar_items(product_id, top_k * 2)
                for item_id, score in cf_similar:
                    similar_items[item_id] = similar_items.get(item_id, 0) + self.collaborative_weight * score
            
            # Get from content-based
            if self.is_trained['content']:
                cb_similar = self.content_model.get_similar_products_embeddings(product_id, top_k * 2)
                for item_id, score in cb_similar:
                    similar_items[item_id] = similar_items.get(item_id, 0) + self.content_weight * score
            
            # Sort and return top-k
            sorted_items = sorted(similar_items.items(), key=lambda x: x[1], reverse=True)
            return sorted_items[:top_k]
        
        else:
            logger.error(f"Invalid method or model not trained: {method}")
            return []
    
    def update_weights(
        self,
        collaborative_weight: float,
        content_weight: float,
        deep_learning_weight: float
    ):
        """
        Update model weights.
        
        Args:
            collaborative_weight: New collaborative filtering weight
            content_weight: New content-based filtering weight
            deep_learning_weight: New deep learning weight
        """
        total = collaborative_weight + content_weight + deep_learning_weight
        
        self.collaborative_weight = collaborative_weight / total
        self.content_weight = content_weight / total
        self.deep_learning_weight = deep_learning_weight / total
        
        logger.info(
            f"Weights updated: CF={self.collaborative_weight:.2f}, "
            f"CB={self.content_weight:.2f}, DL={self.deep_learning_weight:.2f}"
        )
    
    def save_models(self, base_path: str = "models/saved"):
        """Save all trained models."""
        import os
        os.makedirs(base_path, exist_ok=True)
        
        if self.is_trained['collaborative']:
            self.collaborative_model.save(f"{base_path}/collaborative_model.pkl")
        
        if self.is_trained['content']:
            self.content_model.save(f"{base_path}/content_model.pkl")
        
        if self.is_trained['deep_learning']:
            self.deep_model.save(f"{base_path}/deep_model.h5")
        
        logger.info(f"Models saved to {base_path}")
    
    def load_models(self, base_path: str = "models/saved"):
        """Load all trained models."""
        try:
            self.collaborative_model.load(f"{base_path}/collaborative_model.pkl")
            self.is_trained['collaborative'] = True
        except Exception as e:
            logger.warning(f"Could not load collaborative model: {e}")
        
        try:
            self.content_model.load(f"{base_path}/content_model.pkl")
            self.is_trained['content'] = True
        except Exception as e:
            logger.warning(f"Could not load content model: {e}")
        
        try:
            self.deep_model.load(f"{base_path}/deep_model.h5")
            self.is_trained['deep_learning'] = True
        except Exception as e:
            logger.warning(f"Could not load deep learning model: {e}")
        
        logger.info(f"Models loaded from {base_path}")
