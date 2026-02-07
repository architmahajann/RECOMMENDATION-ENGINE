"""Model training pipeline for recommendation engine."""
import pandas as pd
import numpy as np
from sqlalchemy.orm import Session
from database.connection import SessionLocal
from database.models import User, Product, Interaction, Rating, Purchase
from data_preprocessing.preprocessor import DataPreprocessor
from data_preprocessing.feature_engineering import FeatureEngineering
from models.hybrid_recommender import HybridRecommender
from evaluation.metrics import RecommendationMetrics
from config import settings
import logging
from datetime import datetime
import os

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class TrainingPipeline:
    """End-to-end training pipeline for recommendation models."""
    
    def __init__(self):
        """Initialize training pipeline."""
        self.db = SessionLocal()
        self.preprocessor = DataPreprocessor()
        self.feature_engineer = FeatureEngineering()
        self.hybrid_recommender = HybridRecommender()
        
    def load_data(self) -> tuple:
        """
        Load data from database.
        
        Returns:
            Tuple of (users_df, products_df, interactions_df, ratings_df, purchases_df)
        """
        logger.info("Loading data from database...")
        
        # Load users
        users = self.db.query(User).all()
        users_df = pd.DataFrame([{
            'id': u.id,
            'username': u.username,
            'age': u.age,
            'gender': u.gender,
            'location': u.location
        } for u in users])
        
        # Load products
        products = self.db.query(Product).all()
        products_df = pd.DataFrame([{
            'id': p.id,
            'product_id': p.product_id,
            'name': p.name,
            'description': p.description,
            'category': p.category,
            'subcategory': p.subcategory,
            'brand': p.brand,
            'price': p.price
        } for p in products])
        
        # Load interactions
        interactions = self.db.query(Interaction).all()
        interactions_df = pd.DataFrame([{
            'user_id': i.user_id,
            'product_id': i.product_id,
            'interaction_type': i.interaction_type,
            'interaction_value': i.interaction_value,
            'timestamp': i.timestamp
        } for i in interactions])
        
        # Load ratings
        ratings = self.db.query(Rating).all()
        ratings_df = pd.DataFrame([{
            'user_id': r.user_id,
            'product_id': r.product_id,
            'rating': r.rating,
            'timestamp': r.timestamp
        } for r in ratings])
        
        # Load purchases
        purchases = self.db.query(Purchase).all()
        purchases_df = pd.DataFrame([{
            'user_id': p.user_id,
            'product_id': p.product_id,
            'quantity': p.quantity,
            'price_paid': p.price_paid,
            'timestamp': p.timestamp
        } for p in purchases])
        
        logger.info(f"Loaded: {len(users_df)} users, {len(products_df)} products, "
                   f"{len(interactions_df)} interactions, {len(ratings_df)} ratings, "
                   f"{len(purchases_df)} purchases")
        
        return users_df, products_df, interactions_df, ratings_df, purchases_df
    
    def preprocess_data(
        self,
        interactions_df: pd.DataFrame,
        products_df: pd.DataFrame
    ) -> tuple:
        """
        Preprocess interaction data.
        
        Args:
            interactions_df: Raw interactions
            products_df: Product information
            
        Returns:
            Tuple of (train_df, test_df, metadata)
        """
        logger.info("Preprocessing data...")
        
        # Calculate weighted interactions
        interactions_df = self.preprocessor.calculate_interaction_weights(interactions_df)
        
        # Apply time decay
        interactions_df = self.preprocessor.apply_time_decay(interactions_df)
        
        # Prepare interaction matrix
        interactions_df, metadata = self.preprocessor.prepare_interaction_matrix(
            interactions_df,
            min_user_interactions=settings.MIN_INTERACTIONS,
            min_product_interactions=settings.MIN_INTERACTIONS
        )
        
        # Create train-test split
        train_df, test_df = self.preprocessor.create_train_test_split(
            interactions_df,
            test_size=0.2,
            method='temporal'
        )
        
        logger.info("Data preprocessing completed")
        
        return train_df, test_df, metadata
    
    def train_models(
        self,
        train_df: pd.DataFrame,
        products_df: pd.DataFrame
    ):
        """
        Train all models in the hybrid system.
        
        Args:
            train_df: Training data
            products_df: Product information
        """
        logger.info("Training models...")
        
        # Train hybrid recommender
        self.hybrid_recommender.fit(
            interactions_df=train_df,
            products_df=products_df,
            train_all=True
        )
        
        logger.info("Model training completed")
    
    def evaluate_models(
        self,
        test_df: pd.DataFrame,
        k: int = 10
    ) -> dict:
        """
        Evaluate model performance.
        
        Args:
            test_df: Test data
            k: Number of recommendations
            
        Returns:
            Dictionary of metrics
        """
        logger.info("Evaluating models...")
        
        # Get unique users from test set
        test_users = test_df['user_id'].unique()
        
        # Generate recommendations
        recommendations = []
        ground_truth = []
        
        for user_id in test_users[:100]:  # Evaluate on subset for speed
            # Get recommendations
            try:
                recs = self.hybrid_recommender.predict(
                    user_id=user_id,
                    top_k=k,
                    exclude_interacted=True
                )
                
                recommended_items = [r[0] for r in recs]
                
                # Get ground truth (actual interactions in test set)
                actual_items = test_df[test_df['user_id'] == user_id]['product_id'].tolist()
                
                recommendations.append(recommended_items)
                ground_truth.append(actual_items)
                
            except Exception as e:
                logger.warning(f"Failed to generate recommendations for user {user_id}: {e}")
                continue
        
        # Calculate metrics
        predictions_df = pd.DataFrame({
            'user_id': range(len(recommendations)),
            'recommended': recommendations
        })
        
        truth_df = pd.DataFrame({
            'user_id': range(len(ground_truth)),
            'relevant': ground_truth
        })
        
        metrics = RecommendationMetrics.calculate_all_metrics(
            predictions_df,
            truth_df,
            k=k
        )
        
        logger.info("Evaluation completed")
        logger.info(f"Metrics: {metrics}")
        
        return metrics
    
    def save_models(self, output_dir: str = "models/saved"):
        """
        Save trained models.
        
        Args:
            output_dir: Directory to save models
        """
        logger.info(f"Saving models to {output_dir}...")
        
        os.makedirs(output_dir, exist_ok=True)
        self.hybrid_recommender.save_models(output_dir)
        
        logger.info("Models saved successfully")
    
    def run(self, save_models: bool = True):
        """
        Run the complete training pipeline.
        
        Args:
            save_models: Whether to save trained models
        """
        logger.info("="*80)
        logger.info("Starting Training Pipeline")
        logger.info("="*80)
        
        start_time = datetime.now()
        
        try:
            # 1. Load data
            users_df, products_df, interactions_df, ratings_df, purchases_df = self.load_data()
            
            # 2. Preprocess data
            train_df, test_df, metadata = self.preprocess_data(interactions_df, products_df)
            
            logger.info(f"Dataset statistics: {metadata}")
            
            # 3. Train models
            self.train_models(train_df, products_df)
            
            # 4. Evaluate models
            metrics = self.evaluate_models(test_df, k=settings.TOP_K_RECOMMENDATIONS)
            
            # 5. Save models
            if save_models:
                self.save_models()
            
            # Log summary
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            logger.info("="*80)
            logger.info("Training Pipeline Completed Successfully")
            logger.info(f"Duration: {duration:.2f} seconds")
            logger.info("="*80)
            logger.info("Performance Metrics:")
            for metric_name, value in metrics.items():
                logger.info(f"  {metric_name}: {value:.4f}")
            logger.info("="*80)
            
            return {
                'status': 'success',
                'duration': duration,
                'metrics': metrics,
                'metadata': metadata
            }
            
        except Exception as e:
            logger.error(f"Training pipeline failed: {e}")
            raise
        
        finally:
            self.db.close()


if __name__ == "__main__":
    pipeline = TrainingPipeline()
    result = pipeline.run(save_models=True)
    
    print("\n" + "="*80)
    print("TRAINING SUMMARY")
    print("="*80)
    print(f"Status: {result['status']}")
    print(f"Duration: {result['duration']:.2f} seconds")
    print("\nPerformance Metrics:")
    for metric, value in result['metrics'].items():
        print(f"  {metric}: {value:.4f}")
    print("="*80)
