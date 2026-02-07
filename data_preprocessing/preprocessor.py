"""Data preprocessing utilities for recommendation engine."""
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from typing import Tuple, Dict, List
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class DataPreprocessor:
    """Preprocess user, product, and interaction data for recommendation models."""
    
    def __init__(self):
        self.user_encoder = LabelEncoder()
        self.product_encoder = LabelEncoder()
        self.category_encoder = LabelEncoder()
        self.scaler = StandardScaler()
        
    def prepare_interaction_matrix(
        self, 
        interactions_df: pd.DataFrame,
        min_user_interactions: int = 5,
        min_product_interactions: int = 5
    ) -> Tuple[pd.DataFrame, Dict]:
        """
        Prepare user-item interaction matrix.
        
        Args:
            interactions_df: DataFrame with columns [user_id, product_id, interaction_value]
            min_user_interactions: Minimum interactions per user
            min_product_interactions: Minimum interactions per product
            
        Returns:
            Tuple of (filtered_df, metadata_dict)
        """
        logger.info(f"Initial interactions: {len(interactions_df)}")
        
        # Filter users and products with minimum interactions
        user_counts = interactions_df['user_id'].value_counts()
        product_counts = interactions_df['product_id'].value_counts()
        
        valid_users = user_counts[user_counts >= min_user_interactions].index
        valid_products = product_counts[product_counts >= min_product_interactions].index
        
        filtered_df = interactions_df[
            (interactions_df['user_id'].isin(valid_users)) &
            (interactions_df['product_id'].isin(valid_products))
        ].copy()
        
        logger.info(f"Filtered interactions: {len(filtered_df)}")
        logger.info(f"Unique users: {filtered_df['user_id'].nunique()}")
        logger.info(f"Unique products: {filtered_df['product_id'].nunique()}")
        
        # Calculate sparsity
        n_users = filtered_df['user_id'].nunique()
        n_products = filtered_df['product_id'].nunique()
        sparsity = 1 - (len(filtered_df) / (n_users * n_products))
        
        metadata = {
            'n_users': n_users,
            'n_products': n_products,
            'n_interactions': len(filtered_df),
            'sparsity': sparsity,
            'density': 1 - sparsity
        }
        
        logger.info(f"Matrix sparsity: {sparsity:.4f}")
        
        return filtered_df, metadata
    
    def encode_ids(
        self, 
        df: pd.DataFrame,
        fit: bool = True
    ) -> pd.DataFrame:
        """
        Encode user and product IDs to continuous integers.
        
        Args:
            df: DataFrame with user_id and product_id columns
            fit: Whether to fit encoders (True for training, False for inference)
            
        Returns:
            DataFrame with encoded IDs
        """
        df = df.copy()
        
        if fit:
            df['user_idx'] = self.user_encoder.fit_transform(df['user_id'])
            df['product_idx'] = self.product_encoder.fit_transform(df['product_id'])
        else:
            # Handle unseen users/products
            df['user_idx'] = df['user_id'].map(
                lambda x: self.user_encoder.transform([x])[0] 
                if x in self.user_encoder.classes_ else -1
            )
            df['product_idx'] = df['product_id'].map(
                lambda x: self.product_encoder.transform([x])[0] 
                if x in self.product_encoder.classes_ else -1
            )
        
        return df
    
    def calculate_interaction_weights(
        self, 
        interactions_df: pd.DataFrame,
        interaction_weights: Dict[str, float] = None
    ) -> pd.DataFrame:
        """
        Calculate weighted interaction values based on interaction types.
        
        Args:
            interactions_df: DataFrame with interaction_type column
            interaction_weights: Dictionary mapping interaction types to weights
            
        Returns:
            DataFrame with weighted interaction_value column
        """
        if interaction_weights is None:
            interaction_weights = {
                'view': 1.0,
                'click': 2.0,
                'cart_add': 3.0,
                'wishlist_add': 3.5,
                'rating': 4.0,
                'purchase': 5.0
            }
        
        df = interactions_df.copy()
        df['interaction_value'] = df['interaction_type'].map(interaction_weights).fillna(1.0)
        
        return df
    
    def apply_time_decay(
        self, 
        interactions_df: pd.DataFrame,
        half_life_days: int = 30
    ) -> pd.DataFrame:
        """
        Apply time decay to interaction values.
        
        Args:
            interactions_df: DataFrame with timestamp column
            half_life_days: Number of days for value to decay by half
            
        Returns:
            DataFrame with time-decayed interaction values
        """
        df = interactions_df.copy()
        
        # Calculate days since interaction
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        current_time = datetime.utcnow()
        df['days_ago'] = (current_time - df['timestamp']).dt.days
        
        # Apply exponential decay
        decay_factor = np.exp(-np.log(2) * df['days_ago'] / half_life_days)
        df['interaction_value'] = df['interaction_value'] * decay_factor
        
        return df
    
    def create_train_test_split(
        self,
        interactions_df: pd.DataFrame,
        test_size: float = 0.2,
        method: str = 'temporal'
    ) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Split data into train and test sets.
        
        Args:
            interactions_df: Interaction data
            test_size: Proportion of data for testing
            method: Split method ('temporal', 'random', 'user_based')
            
        Returns:
            Tuple of (train_df, test_df)
        """
        if method == 'temporal':
            # Sort by timestamp and use most recent as test
            df = interactions_df.sort_values('timestamp')
            split_idx = int(len(df) * (1 - test_size))
            train_df = df.iloc[:split_idx]
            test_df = df.iloc[split_idx:]
            
        elif method == 'random':
            # Random split
            df = interactions_df.sample(frac=1, random_state=42)
            split_idx = int(len(df) * (1 - test_size))
            train_df = df.iloc[:split_idx]
            test_df = df.iloc[split_idx:]
            
        elif method == 'user_based':
            # Leave-one-out per user
            train_data = []
            test_data = []
            
            for user_id, group in interactions_df.groupby('user_id'):
                group = group.sort_values('timestamp')
                if len(group) > 1:
                    train_data.append(group.iloc[:-1])
                    test_data.append(group.iloc[-1:])
                else:
                    train_data.append(group)
            
            train_df = pd.concat(train_data, ignore_index=True)
            test_df = pd.concat(test_data, ignore_index=True) if test_data else pd.DataFrame()
            
        else:
            raise ValueError(f"Unknown split method: {method}")
        
        logger.info(f"Train size: {len(train_df)}, Test size: {len(test_df)}")
        
        return train_df, test_df
    
    def aggregate_user_features(
        self,
        interactions_df: pd.DataFrame,
        products_df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Aggregate user features from interaction history.
        
        Args:
            interactions_df: User interaction data
            products_df: Product information
            
        Returns:
            DataFrame with user features
        """
        # Merge interactions with product info
        merged = interactions_df.merge(
            products_df[['id', 'category', 'price', 'brand']],
            left_on='product_id',
            right_on='id',
            how='left'
        )
        
        # Aggregate features per user
        user_features = merged.groupby('user_id').agg({
            'product_id': 'count',  # Total interactions
            'interaction_value': ['sum', 'mean'],  # Interaction strength
            'price': ['mean', 'std', 'min', 'max'],  # Price preferences
            'category': lambda x: x.mode()[0] if len(x) > 0 else None,  # Favorite category
            'brand': lambda x: x.mode()[0] if len(x) > 0 else None  # Favorite brand
        }).reset_index()
        
        user_features.columns = [
            'user_id', 'total_interactions', 'interaction_sum', 'interaction_mean',
            'avg_price', 'price_std', 'min_price', 'max_price',
            'favorite_category', 'favorite_brand'
        ]
        
        return user_features
    
    def normalize_features(
        self,
        features_df: pd.DataFrame,
        numerical_columns: List[str],
        fit: bool = True
    ) -> pd.DataFrame:
        """
        Normalize numerical features.
        
        Args:
            features_df: DataFrame with features
            numerical_columns: List of columns to normalize
            fit: Whether to fit scaler
            
        Returns:
            DataFrame with normalized features
        """
        df = features_df.copy()
        
        if fit:
            df[numerical_columns] = self.scaler.fit_transform(df[numerical_columns])
        else:
            df[numerical_columns] = self.scaler.transform(df[numerical_columns])
        
        return df
