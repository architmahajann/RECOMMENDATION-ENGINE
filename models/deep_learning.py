"""Deep learning recommendation models using neural networks."""
import numpy as np
import pandas as pd
try:
    from tensorflow import keras
    from tensorflow.keras import layers, Model, regularizers
    from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau, ModelCheckpoint
    TENSORFLOW_AVAILABLE = True
except ImportError:
    keras = None
    layers = None
    Model = None
    regularizers = None
    EarlyStopping = None
    ReduceLROnPlateau = None
    ModelCheckpoint = None
    TENSORFLOW_AVAILABLE = False
from typing import Tuple, List, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class NeuralCollaborativeFiltering(Model):
    """Neural Collaborative Filtering (NCF) model."""
    
    def __init__(
        self,
        num_users: int,
        num_items: int,
        embedding_dim: int = 128,
        hidden_layers: List[int] = [256, 128, 64],
        dropout_rate: float = 0.2,
        l2_reg: float = 1e-6
    ):
        """
        Initialize NCF model.
        
        Args:
            num_users: Number of unique users
            num_items: Number of unique items
            embedding_dim: Dimension of embeddings
            hidden_layers: List of hidden layer sizes
            dropout_rate: Dropout rate
            l2_reg: L2 regularization factor
        """
        super(NeuralCollaborativeFiltering, self).__init__()
        
        self.num_users = num_users
        self.num_items = num_items
        
        # User and item embeddings for GMF (Generalized Matrix Factorization)
        self.user_embedding_gmf = layers.Embedding(
            num_users,
            embedding_dim,
            embeddings_regularizer=regularizers.l2(l2_reg),
            name='user_embedding_gmf'
        )
        self.item_embedding_gmf = layers.Embedding(
            num_items,
            embedding_dim,
            embeddings_regularizer=regularizers.l2(l2_reg),
            name='item_embedding_gmf'
        )
        
        # User and item embeddings for MLP
        self.user_embedding_mlp = layers.Embedding(
            num_users,
            embedding_dim,
            embeddings_regularizer=regularizers.l2(l2_reg),
            name='user_embedding_mlp'
        )
        self.item_embedding_mlp = layers.Embedding(
            num_items,
            embedding_dim,
            embeddings_regularizer=regularizers.l2(l2_reg),
            name='item_embedding_mlp'
        )
        
        # MLP layers
        self.mlp_layers = []
        for units in hidden_layers:
            self.mlp_layers.append(layers.Dense(
                units,
                activation='relu',
                kernel_regularizer=regularizers.l2(l2_reg)
            ))
            self.mlp_layers.append(layers.Dropout(dropout_rate))
        
        # Final prediction layer
        self.output_layer = layers.Dense(1, activation='sigmoid')
    
    def call(self, inputs, training=False):
        """Forward pass."""
        user_input, item_input = inputs
        
        # GMF part
        user_gmf = self.user_embedding_gmf(user_input)
        item_gmf = self.item_embedding_gmf(item_input)
        gmf_vector = layers.Multiply()([user_gmf, item_gmf])
        
        # MLP part
        user_mlp = self.user_embedding_mlp(user_input)
        item_mlp = self.item_embedding_mlp(item_input)
        mlp_vector = layers.Concatenate()([user_mlp, item_mlp])
        
        for layer in self.mlp_layers:
            mlp_vector = layer(mlp_vector, training=training)
        
        # Combine GMF and MLP
        combined = layers.Concatenate()([gmf_vector, mlp_vector])
        
        # Output
        output = self.output_layer(combined)
        
        return output


class DeepRecommender:
    """Deep learning-based recommendation system."""
    
    def __init__(
        self,
        embedding_dim: int = 128,
        hidden_layers: List[int] = [256, 128, 64],
        learning_rate: float = 0.001,
        batch_size: int = 256,
        epochs: int = 50
    ):
        """
        Initialize deep recommender.
        
        Args:
            embedding_dim: Embedding dimension
            hidden_layers: Hidden layer configuration
            learning_rate: Learning rate
            batch_size: Batch size
            epochs: Number of epochs
        """
        self.embedding_dim = embedding_dim
        self.hidden_layers = hidden_layers
        self.learning_rate = learning_rate
        self.batch_size = batch_size
        self.epochs = epochs
        
        self.model = None
        self.user_mapping = {}
        self.item_mapping = {}
        self.num_users = 0
        self.num_items = 0
    
    def prepare_data(
        self,
        interactions_df: pd.DataFrame,
        validation_split: float = 0.2
    ) -> Tuple:
        """
        Prepare data for training.
        
        Args:
            interactions_df: DataFrame with user_id, product_id, interaction_value
            validation_split: Validation split ratio
            
        Returns:
            Tuple of (train_data, val_data)
        """
        # Create mappings
        unique_users = interactions_df['user_id'].unique()
        unique_items = interactions_df['product_id'].unique()
        
        self.user_mapping = {user: idx for idx, user in enumerate(unique_users)}
        self.item_mapping = {item: idx for idx, item in enumerate(unique_items)}
        
        self.num_users = len(unique_users)
        self.num_items = len(unique_items)
        
        # Encode IDs
        user_indices = [self.user_mapping[u] for u in interactions_df['user_id']]
        item_indices = [self.item_mapping[i] for i in interactions_df['product_id']]
        
        # Normalize interaction values to [0, 1]
        interactions = interactions_df['interaction_value'].values
        interactions_normalized = (interactions - interactions.min()) / (interactions.max() - interactions.min())
        
        # Split data
        split_idx = int(len(user_indices) * (1 - validation_split))
        
        train_data = (
            [np.array(user_indices[:split_idx]), np.array(item_indices[:split_idx])],
            np.array(interactions_normalized[:split_idx])
        )
        
        val_data = (
            [np.array(user_indices[split_idx:]), np.array(item_indices[split_idx:])],
            np.array(interactions_normalized[split_idx:])
        )
        
        return train_data, val_data
    
    def build_model(self):
        """Build the NCF model."""
        self.model = NeuralCollaborativeFiltering(
            num_users=self.num_users,
            num_items=self.num_items,
            embedding_dim=self.embedding_dim,
            hidden_layers=self.hidden_layers
        )
        
        # Compile model
        self.model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=self.learning_rate),
            loss='binary_crossentropy',
            metrics=['mae', 'mse']
        )
        
        logger.info(f"Model built with {self.num_users} users and {self.num_items} items")
    
    def fit(
        self,
        interactions_df: pd.DataFrame,
        validation_split: float = 0.2,
        callbacks: List = None
    ):
        """
        Train the model.
        
        Args:
            interactions_df: Training data
            validation_split: Validation split ratio
            callbacks: List of Keras callbacks
        """
        logger.info("Preparing training data...")
        train_data, val_data = self.prepare_data(interactions_df, validation_split)
        
        logger.info("Building model...")
        self.build_model()
        
        # Default callbacks
        if callbacks is None:
            callbacks = [
                EarlyStopping(
                    monitor='val_loss',
                    patience=5,
                    restore_best_weights=True
                ),
                ReduceLROnPlateau(
                    monitor='val_loss',
                    factor=0.5,
                    patience=3,
                    min_lr=1e-7
                ),
                ModelCheckpoint(
                    'models/checkpoints/ncf_best.h5',
                    monitor='val_loss',
                    save_best_only=True,
                    save_weights_only=True
                )
            ]
        
        logger.info("Training model...")
        history = self.model.fit(
            train_data[0],
            train_data[1],
            batch_size=self.batch_size,
            epochs=self.epochs,
            validation_data=(val_data[0], val_data[1]),
            callbacks=callbacks,
            verbose=1
        )
        
        logger.info("Training completed")
        return history
    
    def predict(
        self,
        user_id: int,
        top_k: int = 10,
        exclude_interacted: List[int] = None
    ) -> List[Tuple[int, float]]:
        """
        Generate recommendations for a user.
        
        Args:
            user_id: User ID
            top_k: Number of recommendations
            exclude_interacted: List of product IDs to exclude
            
        Returns:
            List of (product_id, score) tuples
        """
        if user_id not in self.user_mapping:
            logger.warning(f"User {user_id} not in training data")
            return []
        
        user_idx = self.user_mapping[user_id]
        
        # Prepare all items for prediction
        all_item_indices = np.arange(self.num_items)
        user_indices = np.full(self.num_items, user_idx)
        
        # Predict scores
        scores = self.model.predict(
            [user_indices, all_item_indices],
            batch_size=512,
            verbose=0
        ).flatten()
        
        # Exclude interacted items
        if exclude_interacted:
            for item_id in exclude_interacted:
                if item_id in self.item_mapping:
                    item_idx = self.item_mapping[item_id]
                    scores[item_idx] = -1
        
        # Get top-k
        top_indices = np.argsort(scores)[::-1][:top_k]
        
        # Convert back to item IDs
        reverse_item_mapping = {idx: item_id for item_id, idx in self.item_mapping.items()}
        recommendations = [
            (reverse_item_mapping[idx], float(scores[idx]))
            for idx in top_indices
            if scores[idx] > 0
        ]
        
        return recommendations
    
    def predict_batch(
        self,
        user_ids: List[int],
        item_ids: List[int]
    ) -> np.ndarray:
        """
        Predict scores for user-item pairs.
        
        Args:
            user_ids: List of user IDs
            item_ids: List of item IDs
            
        Returns:
            Array of prediction scores
        """
        user_indices = [
            self.user_mapping[u] for u in user_ids 
            if u in self.user_mapping
        ]
        item_indices = [
            self.item_mapping[i] for i in item_ids 
            if i in self.item_mapping
        ]
        
        if not user_indices or not item_indices:
            return np.array([])
        
        scores = self.model.predict(
            [np.array(user_indices), np.array(item_indices)],
            batch_size=512,
            verbose=0
        )
        
        return scores.flatten()
    
    def get_user_embedding(self, user_id: int) -> np.ndarray:
        """Get user embedding vector."""
        if user_id not in self.user_mapping:
            return None
        
        user_idx = self.user_mapping[user_id]
        embedding = self.model.user_embedding_gmf(np.array([user_idx]))
        
        return embedding.numpy()[0]
    
    def get_item_embedding(self, item_id: int) -> np.ndarray:
        """Get item embedding vector."""
        if item_id not in self.item_mapping:
            return None
        
        item_idx = self.item_mapping[item_id]
        embedding = self.model.item_embedding_gmf(np.array([item_idx]))
        
        return embedding.numpy()[0]
    
    def save(self, filepath: str):
        """Save model weights and mappings."""
        self.model.save_weights(filepath)
        
        # Save mappings
        mapping_file = filepath.replace('.h5', '_mappings.npz')
        np.savez(
            mapping_file,
            user_mapping=self.user_mapping,
            item_mapping=self.item_mapping,
            num_users=self.num_users,
            num_items=self.num_items
        )
        
        logger.info(f"Model saved to {filepath}")
    
    def load(self, filepath: str):
        """Load model weights and mappings."""
        # Load mappings
        mapping_file = filepath.replace('.h5', '_mappings.npz')
        data = np.load(mapping_file, allow_pickle=True)
        
        self.user_mapping = data['user_mapping'].item()
        self.item_mapping = data['item_mapping'].item()
        self.num_users = int(data['num_users'])
        self.num_items = int(data['num_items'])
        
        # Build and load model
        self.build_model()
        self.model.load_weights(filepath)
        
        logger.info(f"Model loaded from {filepath}")
