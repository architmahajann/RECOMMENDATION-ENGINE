"""Content-based filtering using NLP on product descriptions."""
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
import re
from typing import List, Tuple, Dict
import logging
import pickle

logger = logging.getLogger(__name__)


class ContentBasedRecommender:
    """Content-based recommendation using TF-IDF and semantic embeddings."""
    
    def __init__(
        self, 
        use_embeddings: bool = True,
        embedding_model: str = 'all-MiniLM-L6-v2'
    ):
        """
        Initialize content-based recommender.
        
        Args:
            use_embeddings: Whether to use sentence embeddings
            embedding_model: Name of the sentence transformer model
        """
        self.use_embeddings = use_embeddings
        self.tfidf_vectorizer = TfidfVectorizer(
            max_features=5000,
            ngram_range=(1, 2),
            stop_words='english'
        )
        
        if use_embeddings:
            self.embedding_model = SentenceTransformer(embedding_model)
        else:
            self.embedding_model = None
        
        self.product_features_tfidf = None
        self.product_features_embeddings = None
        self.product_mapping = {}
        self.products_df = None
        
        # Download NLTK data
        try:
            nltk.data.find('corpora/stopwords')
        except LookupError:
            nltk.download('stopwords', quiet=True)
            nltk.download('punkt', quiet=True)
            nltk.download('wordnet', quiet=True)
        
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words('english'))
    
    def preprocess_text(self, text: str) -> str:
        """
        Preprocess product description text.
        
        Args:
            text: Raw text
            
        Returns:
            Preprocessed text
        """
        if pd.isna(text):
            return ""
        
        # Lowercase
        text = text.lower()
        
        # Remove special characters and digits
        text = re.sub(r'[^a-zA-Z\s]', '', text)
        
        # Tokenize
        tokens = word_tokenize(text)
        
        # Remove stopwords and lemmatize
        tokens = [
            self.lemmatizer.lemmatize(token)
            for token in tokens
            if token not in self.stop_words and len(token) > 2
        ]
        
        return ' '.join(tokens)
    
    def create_product_features(self, products_df: pd.DataFrame) -> pd.DataFrame:
        """
        Create combined text features from product data.
        
        Args:
            products_df: DataFrame with product information
            
        Returns:
            DataFrame with combined features
        """
        df = products_df.copy()
        
        # Combine relevant text fields
        df['combined_features'] = (
            df['name'].fillna('') + ' ' +
            df['description'].fillna('') + ' ' +
            df['category'].fillna('') + ' ' +
            df['subcategory'].fillna('') + ' ' +
            df['brand'].fillna('')
        )
        
        # Preprocess
        df['processed_features'] = df['combined_features'].apply(self.preprocess_text)
        
        return df
    
    def fit(self, products_df: pd.DataFrame):
        """
        Fit the content-based model.
        
        Args:
            products_df: DataFrame with product information
        """
        logger.info("Fitting Content-Based Recommender...")
        
        self.products_df = self.create_product_features(products_df)
        self.product_mapping = {
            prod_id: idx 
            for idx, prod_id in enumerate(self.products_df['id'].values)
        }
        
        # TF-IDF features
        logger.info("Creating TF-IDF features...")
        self.product_features_tfidf = self.tfidf_vectorizer.fit_transform(
            self.products_df['processed_features']
        )
        
        # Sentence embeddings
        if self.use_embeddings:
            logger.info("Creating sentence embeddings...")
            self.product_features_embeddings = self.embedding_model.encode(
                self.products_df['combined_features'].tolist(),
                show_progress_bar=True,
                batch_size=32
            )
        
        logger.info(f"Trained on {len(self.products_df)} products")
    
    def get_similar_products_tfidf(
        self, 
        product_id: int, 
        top_k: int = 10
    ) -> List[Tuple[int, float]]:
        """
        Find similar products using TF-IDF.
        
        Args:
            product_id: Product ID
            top_k: Number of similar products
            
        Returns:
            List of (product_id, similarity_score) tuples
        """
        if product_id not in self.product_mapping:
            logger.warning(f"Product {product_id} not found")
            return []
        
        product_idx = self.product_mapping[product_id]
        
        # Calculate cosine similarity
        product_vector = self.product_features_tfidf[product_idx]
        similarities = cosine_similarity(product_vector, self.product_features_tfidf)[0]
        
        # Get top-k (excluding the product itself)
        similar_indices = np.argsort(similarities)[::-1][1:top_k+1]
        
        # Convert back to product IDs
        reverse_mapping = {idx: prod_id for prod_id, idx in self.product_mapping.items()}
        recommendations = [
            (reverse_mapping[idx], float(similarities[idx]))
            for idx in similar_indices
        ]
        
        return recommendations
    
    def get_similar_products_embeddings(
        self, 
        product_id: int, 
        top_k: int = 10
    ) -> List[Tuple[int, float]]:
        """
        Find similar products using semantic embeddings.
        
        Args:
            product_id: Product ID
            top_k: Number of similar products
            
        Returns:
            List of (product_id, similarity_score) tuples
        """
        if not self.use_embeddings:
            raise ValueError("Embeddings not enabled")
        
        if product_id not in self.product_mapping:
            logger.warning(f"Product {product_id} not found")
            return []
        
        product_idx = self.product_mapping[product_id]
        
        # Calculate cosine similarity
        product_vector = self.product_features_embeddings[product_idx].reshape(1, -1)
        similarities = cosine_similarity(
            product_vector, 
            self.product_features_embeddings
        )[0]
        
        # Get top-k (excluding the product itself)
        similar_indices = np.argsort(similarities)[::-1][1:top_k+1]
        
        # Convert back to product IDs
        reverse_mapping = {idx: prod_id for prod_id, idx in self.product_mapping.items()}
        recommendations = [
            (reverse_mapping[idx], float(similarities[idx]))
            for idx in similar_indices
        ]
        
        return recommendations
    
    def recommend_for_user(
        self,
        user_interactions: List[int],
        interaction_weights: List[float] = None,
        top_k: int = 10,
        use_embeddings: bool = True
    ) -> List[Tuple[int, float]]:
        """
        Recommend products for a user based on their interaction history.
        
        Args:
            user_interactions: List of product IDs user interacted with
            interaction_weights: Weights for each interaction
            top_k: Number of recommendations
            use_embeddings: Whether to use embeddings or TF-IDF
            
        Returns:
            List of (product_id, score) tuples
        """
        if not user_interactions:
            logger.warning("No user interactions provided")
            return []
        
        # Default equal weights
        if interaction_weights is None:
            interaction_weights = [1.0] * len(user_interactions)
        
        # Normalize weights
        total_weight = sum(interaction_weights)
        interaction_weights = [w / total_weight for w in interaction_weights]
        
        # Get user profile vector
        if use_embeddings and self.use_embeddings:
            user_profile = np.zeros(self.product_features_embeddings.shape[1])
            
            for product_id, weight in zip(user_interactions, interaction_weights):
                if product_id in self.product_mapping:
                    product_idx = self.product_mapping[product_id]
                    user_profile += weight * self.product_features_embeddings[product_idx]
            
            # Calculate similarity to all products
            similarities = cosine_similarity(
                user_profile.reshape(1, -1),
                self.product_features_embeddings
            )[0]
        else:
            # Use TF-IDF
            user_profile = np.zeros(self.product_features_tfidf.shape[1])
            
            for product_id, weight in zip(user_interactions, interaction_weights):
                if product_id in self.product_mapping:
                    product_idx = self.product_mapping[product_id]
                    user_profile += weight * self.product_features_tfidf[product_idx].toarray()[0]
            
            # Calculate similarity to all products
            similarities = cosine_similarity(
                user_profile.reshape(1, -1),
                self.product_features_tfidf
            )[0]
        
        # Exclude already interacted products
        for product_id in user_interactions:
            if product_id in self.product_mapping:
                similarities[self.product_mapping[product_id]] = -1
        
        # Get top-k
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        # Convert back to product IDs
        reverse_mapping = {idx: prod_id for prod_id, idx in self.product_mapping.items()}
        recommendations = [
            (reverse_mapping[idx], float(similarities[idx]))
            for idx in top_indices
            if similarities[idx] > 0
        ]
        
        return recommendations
    
    def get_product_keywords(self, product_id: int, top_n: int = 10) -> List[str]:
        """
        Extract top keywords for a product.
        
        Args:
            product_id: Product ID
            top_n: Number of keywords
            
        Returns:
            List of keywords
        """
        if product_id not in self.product_mapping:
            return []
        
        product_idx = self.product_mapping[product_id]
        
        # Get TF-IDF scores
        feature_names = self.tfidf_vectorizer.get_feature_names_out()
        tfidf_scores = self.product_features_tfidf[product_idx].toarray()[0]
        
        # Get top features
        top_indices = np.argsort(tfidf_scores)[::-1][:top_n]
        keywords = [feature_names[idx] for idx in top_indices if tfidf_scores[idx] > 0]
        
        return keywords
    
    def save(self, filepath: str):
        """Save model to disk."""
        with open(filepath, 'wb') as f:
            pickle.dump({
                'tfidf_vectorizer': self.tfidf_vectorizer,
                'product_features_tfidf': self.product_features_tfidf,
                'product_features_embeddings': self.product_features_embeddings,
                'product_mapping': self.product_mapping,
                'products_df': self.products_df,
                'use_embeddings': self.use_embeddings
            }, f)
        logger.info(f"Model saved to {filepath}")
    
    def load(self, filepath: str):
        """Load model from disk."""
        with open(filepath, 'rb') as f:
            data = pickle.load(f)
            self.tfidf_vectorizer = data['tfidf_vectorizer']
            self.product_features_tfidf = data['product_features_tfidf']
            self.product_features_embeddings = data['product_features_embeddings']
            self.product_mapping = data['product_mapping']
            self.products_df = data['products_df']
            self.use_embeddings = data['use_embeddings']
        logger.info(f"Model loaded from {filepath}")
