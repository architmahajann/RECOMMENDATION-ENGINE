"""Feature engineering for recommendation models."""
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
import logging

logger = logging.getLogger(__name__)


class FeatureEngineering:
    """Create advanced features for recommendation models."""
    
    @staticmethod
    def create_user_features(
        interactions_df: pd.DataFrame,
        purchases_df: pd.DataFrame = None,
        ratings_df: pd.DataFrame = None
    ) -> pd.DataFrame:
        """
        Create comprehensive user features.
        
        Args:
            interactions_df: User interactions
            purchases_df: Purchase history
            ratings_df: User ratings
            
        Returns:
            DataFrame with user features
        """
        features = {}
        
        # Interaction-based features
        user_interactions = interactions_df.groupby('user_id').agg({
            'product_id': 'count',
            'interaction_value': ['sum', 'mean', 'std'],
            'timestamp': ['min', 'max']
        })
        
        user_interactions.columns = [
            'interaction_count', 'interaction_sum', 'interaction_mean', 
            'interaction_std', 'first_interaction', 'last_interaction'
        ]
        
        # Days since first/last interaction
        current_time = pd.Timestamp.now()
        user_interactions['days_since_first'] = (
            current_time - user_interactions['first_interaction']
        ).dt.days
        user_interactions['days_since_last'] = (
            current_time - user_interactions['last_interaction']
        ).dt.days
        
        # Activity recency score
        user_interactions['recency_score'] = np.exp(
            -user_interactions['days_since_last'] / 30
        )
        
        features['interactions'] = user_interactions
        
        # Purchase-based features
        if purchases_df is not None:
            user_purchases = purchases_df.groupby('user_id').agg({
                'product_id': 'count',
                'price_paid': ['sum', 'mean', 'std'],
                'quantity': 'sum'
            })
            
            user_purchases.columns = [
                'purchase_count', 'total_spent', 'avg_order_value', 
                'price_std', 'total_quantity'
            ]
            
            features['purchases'] = user_purchases
        
        # Rating-based features
        if ratings_df is not None:
            user_ratings = ratings_df.groupby('user_id').agg({
                'rating': ['count', 'mean', 'std', 'min', 'max']
            })
            
            user_ratings.columns = [
                'rating_count', 'avg_rating', 'rating_std', 
                'min_rating', 'max_rating'
            ]
            
            # Rating generosity (how generous with high ratings)
            user_ratings['rating_generosity'] = (
                user_ratings['avg_rating'] - ratings_df['rating'].mean()
            )
            
            features['ratings'] = user_ratings
        
        # Combine all features
        user_features = pd.concat(features.values(), axis=1)
        user_features = user_features.fillna(0)
        
        return user_features
    
    @staticmethod
    def create_product_features(
        products_df: pd.DataFrame,
        interactions_df: pd.DataFrame = None,
        ratings_df: pd.DataFrame = None
    ) -> pd.DataFrame:
        """
        Create comprehensive product features.
        
        Args:
            products_df: Product information
            interactions_df: Product interactions
            ratings_df: Product ratings
            
        Returns:
            DataFrame with product features
        """
        features = products_df.copy()
        
        # Price-based features
        features['price_range'] = pd.cut(
            features['price'],
            bins=[0, 25, 50, 100, 200, float('inf')],
            labels=['budget', 'low', 'medium', 'high', 'premium']
        )
        
        # Discount features
        if 'original_price' in features.columns:
            features['has_discount'] = (
                features['original_price'] > features['price']
            ).astype(int)
            features['discount_amount'] = features['original_price'] - features['price']
        
        # Popularity features from interactions
        if interactions_df is not None:
            product_popularity = interactions_df.groupby('product_id').agg({
                'user_id': 'nunique',  # Unique users
                'interaction_value': ['sum', 'mean']
            })
            
            product_popularity.columns = [
                'unique_users', 'total_interactions', 'avg_interaction'
            ]
            
            # Calculate popularity score
            product_popularity['popularity_score'] = (
                product_popularity['unique_users'] * 
                product_popularity['avg_interaction']
            )
            
            features = features.merge(
                product_popularity,
                left_on='id',
                right_index=True,
                how='left'
            )
        
        # Rating features
        if ratings_df is not None:
            product_ratings = ratings_df.groupby('product_id').agg({
                'rating': ['count', 'mean', 'std']
            })
            
            product_ratings.columns = [
                'rating_count', 'avg_rating', 'rating_std'
            ]
            
            features = features.merge(
                product_ratings,
                left_on='id',
                right_index=True,
                how='left'
            )
        
        features = features.fillna(0)
        
        return features
    
    @staticmethod
    def create_interaction_features(
        interactions_df: pd.DataFrame,
        user_features: pd.DataFrame = None,
        product_features: pd.DataFrame = None
    ) -> pd.DataFrame:
        """
        Create features for each user-product interaction.
        
        Args:
            interactions_df: Interaction data
            user_features: Pre-computed user features
            product_features: Pre-computed product features
            
        Returns:
            DataFrame with interaction features
        """
        features = interactions_df.copy()
        
        # Temporal features
        features['timestamp'] = pd.to_datetime(features['timestamp'])
        features['hour'] = features['timestamp'].dt.hour
        features['day_of_week'] = features['timestamp'].dt.dayofweek
        features['is_weekend'] = features['day_of_week'].isin([5, 6]).astype(int)
        features['month'] = features['timestamp'].dt.month
        
        # Time-based patterns
        features['is_morning'] = features['hour'].between(6, 12).astype(int)
        features['is_afternoon'] = features['hour'].between(12, 18).astype(int)
        features['is_evening'] = features['hour'].between(18, 24).astype(int)
        features['is_night'] = features['hour'].between(0, 6).astype(int)
        
        # Merge user features
        if user_features is not None:
            features = features.merge(
                user_features,
                on='user_id',
                how='left'
            )
        
        # Merge product features
        if product_features is not None:
            features = features.merge(
                product_features,
                left_on='product_id',
                right_on='id',
                how='left',
                suffixes=('', '_product')
            )
        
        return features
    
    @staticmethod
    def create_sequence_features(
        interactions_df: pd.DataFrame,
        sequence_length: int = 10
    ) -> Dict[int, List[int]]:
        """
        Create product sequences for each user.
        
        Args:
            interactions_df: Interaction data with timestamps
            sequence_length: Maximum sequence length
            
        Returns:
            Dictionary mapping user_id to product sequence
        """
        interactions_df = interactions_df.sort_values(['user_id', 'timestamp'])
        
        user_sequences = {}
        for user_id, group in interactions_df.groupby('user_id'):
            sequence = group['product_id'].tolist()[-sequence_length:]
            user_sequences[user_id] = sequence
        
        return user_sequences
    
    @staticmethod
    def create_category_affinity_features(
        interactions_df: pd.DataFrame,
        products_df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Create category affinity scores for users.
        
        Args:
            interactions_df: User interactions
            products_df: Product information with categories
            
        Returns:
            DataFrame with user-category affinity scores
        """
        # Merge interactions with product categories
        merged = interactions_df.merge(
            products_df[['id', 'category']],
            left_on='product_id',
            right_on='id',
            how='left'
        )
        
        # Calculate category affinity
        category_affinity = merged.groupby(['user_id', 'category']).agg({
            'interaction_value': 'sum'
        }).reset_index()
        
        # Pivot to wide format
        affinity_matrix = category_affinity.pivot(
            index='user_id',
            columns='category',
            values='interaction_value'
        ).fillna(0)
        
        # Normalize by user
        affinity_matrix = affinity_matrix.div(
            affinity_matrix.sum(axis=1), axis=0
        )
        
        return affinity_matrix
    
    @staticmethod
    def create_brand_affinity_features(
        interactions_df: pd.DataFrame,
        products_df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Create brand affinity scores for users.
        
        Args:
            interactions_df: User interactions
            products_df: Product information with brands
            
        Returns:
            DataFrame with user-brand affinity scores
        """
        # Merge interactions with product brands
        merged = interactions_df.merge(
            products_df[['id', 'brand']],
            left_on='product_id',
            right_on='id',
            how='left'
        )
        
        # Calculate brand affinity
        brand_affinity = merged.groupby(['user_id', 'brand']).agg({
            'interaction_value': 'sum'
        }).reset_index()
        
        # Get top brands per user
        top_brands = brand_affinity.sort_values(
            ['user_id', 'interaction_value'], 
            ascending=[True, False]
        ).groupby('user_id').head(5)
        
        return top_brands
