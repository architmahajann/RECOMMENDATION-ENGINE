"""Model evaluation metrics for recommendation systems."""
import numpy as np
import pandas as pd
from typing import List, Dict, Tuple
from sklearn.metrics import mean_squared_error, mean_absolute_error
import logging

logger = logging.getLogger(__name__)


class RecommendationMetrics:
    """Calculate evaluation metrics for recommendation models."""
    
    @staticmethod
    def precision_at_k(
        recommended: List[int],
        relevant: List[int],
        k: int = 10
    ) -> float:
        """
        Calculate Precision@K.
        
        Args:
            recommended: List of recommended item IDs
            relevant: List of relevant item IDs
            k: Number of top recommendations to consider
            
        Returns:
            Precision@K score
        """
        if not recommended or not relevant:
            return 0.0
        
        recommended_k = recommended[:k]
        relevant_set = set(relevant)
        
        hits = len([item for item in recommended_k if item in relevant_set])
        
        return hits / min(k, len(recommended_k))
    
    @staticmethod
    def recall_at_k(
        recommended: List[int],
        relevant: List[int],
        k: int = 10
    ) -> float:
        """
        Calculate Recall@K.
        
        Args:
            recommended: List of recommended item IDs
            relevant: List of relevant item IDs
            k: Number of top recommendations to consider
            
        Returns:
            Recall@K score
        """
        if not recommended or not relevant:
            return 0.0
        
        recommended_k = recommended[:k]
        relevant_set = set(relevant)
        
        hits = len([item for item in recommended_k if item in relevant_set])
        
        return hits / len(relevant_set) if relevant_set else 0.0
    
    @staticmethod
    def f1_at_k(
        recommended: List[int],
        relevant: List[int],
        k: int = 10
    ) -> float:
        """Calculate F1@K score."""
        precision = RecommendationMetrics.precision_at_k(recommended, relevant, k)
        recall = RecommendationMetrics.recall_at_k(recommended, relevant, k)
        
        if precision + recall == 0:
            return 0.0
        
        return 2 * (precision * recall) / (precision + recall)
    
    @staticmethod
    def average_precision(
        recommended: List[int],
        relevant: List[int]
    ) -> float:
        """
        Calculate Average Precision (AP).
        
        Args:
            recommended: List of recommended item IDs
            relevant: List of relevant item IDs
            
        Returns:
            Average Precision score
        """
        if not recommended or not relevant:
            return 0.0
        
        relevant_set = set(relevant)
        precision_sum = 0.0
        hits = 0
        
        for i, item in enumerate(recommended):
            if item in relevant_set:
                hits += 1
                precision_sum += hits / (i + 1)
        
        return precision_sum / min(len(relevant_set), len(recommended))
    
    @staticmethod
    def mean_average_precision(
        recommendations: List[List[int]],
        relevants: List[List[int]]
    ) -> float:
        """
        Calculate Mean Average Precision (MAP).
        
        Args:
            recommendations: List of recommendation lists
            relevants: List of relevant item lists
            
        Returns:
            MAP score
        """
        if len(recommendations) != len(relevants):
            raise ValueError("recommendations and relevants must have same length")
        
        ap_scores = [
            RecommendationMetrics.average_precision(rec, rel)
            for rec, rel in zip(recommendations, relevants)
        ]
        
        return np.mean(ap_scores)
    
    @staticmethod
    def ndcg_at_k(
        recommended: List[int],
        relevant: List[int],
        k: int = 10
    ) -> float:
        """
        Calculate Normalized Discounted Cumulative Gain (NDCG@K).
        
        Args:
            recommended: List of recommended item IDs
            relevant: List of relevant item IDs
            k: Number of top recommendations
            
        Returns:
            NDCG@K score
        """
        if not recommended or not relevant:
            return 0.0
        
        recommended_k = recommended[:k]
        relevant_set = set(relevant)
        
        # DCG
        dcg = 0.0
        for i, item in enumerate(recommended_k):
            if item in relevant_set:
                dcg += 1.0 / np.log2(i + 2)  # i+2 because positions start at 1
        
        # IDCG (Ideal DCG)
        idcg = sum(1.0 / np.log2(i + 2) for i in range(min(len(relevant_set), k)))
        
        return dcg / idcg if idcg > 0 else 0.0
    
    @staticmethod
    def mean_reciprocal_rank(
        recommendations: List[List[int]],
        relevants: List[List[int]]
    ) -> float:
        """
        Calculate Mean Reciprocal Rank (MRR).
        
        Args:
            recommendations: List of recommendation lists
            relevants: List of relevant item lists
            
        Returns:
            MRR score
        """
        if len(recommendations) != len(relevants):
            raise ValueError("recommendations and relevants must have same length")
        
        reciprocal_ranks = []
        
        for rec, rel in zip(recommendations, relevants):
            relevant_set = set(rel)
            
            for i, item in enumerate(rec):
                if item in relevant_set:
                    reciprocal_ranks.append(1.0 / (i + 1))
                    break
            else:
                reciprocal_ranks.append(0.0)
        
        return np.mean(reciprocal_ranks)
    
    @staticmethod
    def hit_rate_at_k(
        recommendations: List[List[int]],
        relevants: List[List[int]],
        k: int = 10
    ) -> float:
        """
        Calculate Hit Rate@K.
        
        Args:
            recommendations: List of recommendation lists
            relevants: List of relevant item lists
            k: Number of top recommendations
            
        Returns:
            Hit Rate@K score
        """
        if len(recommendations) != len(relevants):
            raise ValueError("recommendations and relevants must have same length")
        
        hits = 0
        
        for rec, rel in zip(recommendations, relevants):
            recommended_k = set(rec[:k])
            relevant_set = set(rel)
            
            if recommended_k & relevant_set:  # Intersection
                hits += 1
        
        return hits / len(recommendations)
    
    @staticmethod
    def coverage(
        recommendations: List[List[int]],
        total_items: int
    ) -> float:
        """
        Calculate catalog coverage.
        
        Args:
            recommendations: List of recommendation lists
            total_items: Total number of items in catalog
            
        Returns:
            Coverage score (0-1)
        """
        recommended_items = set()
        
        for rec in recommendations:
            recommended_items.update(rec)
        
        return len(recommended_items) / total_items
    
    @staticmethod
    def diversity(
        recommendations: List[List[int]],
        item_features: Dict[int, List[float]]
    ) -> float:
        """
        Calculate diversity of recommendations.
        
        Args:
            recommendations: List of recommendation lists
            item_features: Dictionary mapping item IDs to feature vectors
            
        Returns:
            Average diversity score
        """
        diversity_scores = []
        
        for rec in recommendations:
            if len(rec) < 2:
                continue
            
            # Calculate pairwise distances
            distances = []
            for i in range(len(rec)):
                for j in range(i + 1, len(rec)):
                    item1, item2 = rec[i], rec[j]
                    
                    if item1 in item_features and item2 in item_features:
                        feat1 = np.array(item_features[item1])
                        feat2 = np.array(item_features[item2])
                        
                        # Cosine distance
                        similarity = np.dot(feat1, feat2) / (
                            np.linalg.norm(feat1) * np.linalg.norm(feat2)
                        )
                        distance = 1 - similarity
                        distances.append(distance)
            
            if distances:
                diversity_scores.append(np.mean(distances))
        
        return np.mean(diversity_scores) if diversity_scores else 0.0
    
    @staticmethod
    def calculate_all_metrics(
        predictions: pd.DataFrame,
        ground_truth: pd.DataFrame,
        k: int = 10
    ) -> Dict[str, float]:
        """
        Calculate all metrics.
        
        Args:
            predictions: DataFrame with user_id and recommended item lists
            ground_truth: DataFrame with user_id and relevant item lists
            k: Number of top recommendations
            
        Returns:
            Dictionary of metrics
        """
        merged = predictions.merge(ground_truth, on='user_id')
        
        metrics = {
            'precision_at_k': np.mean([
                RecommendationMetrics.precision_at_k(row['recommended'], row['relevant'], k)
                for _, row in merged.iterrows()
            ]),
            'recall_at_k': np.mean([
                RecommendationMetrics.recall_at_k(row['recommended'], row['relevant'], k)
                for _, row in merged.iterrows()
            ]),
            'ndcg_at_k': np.mean([
                RecommendationMetrics.ndcg_at_k(row['recommended'], row['relevant'], k)
                for _, row in merged.iterrows()
            ]),
            'map': RecommendationMetrics.mean_average_precision(
                merged['recommended'].tolist(),
                merged['relevant'].tolist()
            ),
            'mrr': RecommendationMetrics.mean_reciprocal_rank(
                merged['recommended'].tolist(),
                merged['relevant'].tolist()
            ),
            'hit_rate_at_k': RecommendationMetrics.hit_rate_at_k(
                merged['recommended'].tolist(),
                merged['relevant'].tolist(),
                k
            )
        }
        
        return metrics
