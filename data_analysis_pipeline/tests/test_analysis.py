"""
Author: Abdalrhman Morida
Email: abdalrhman30x@gmail.com
GitHub: https://github.com/Abdalrhman10x
------
Tests for feature engineering functionality.
"""
import pytest
import pandas as pd
import numpy as np
from data_analysis_pipeline.services.feature_engineering.features import (
    create_features,
    create_aggregation_features
)


class TestCreateFeatures:
    """Tests for create_features function."""
    
    def test_date_features(self):
        """Test date-based feature creation."""
        df = pd.DataFrame({
            "date": ["2023-01-15", "2023-06-20", "2023-12-25"],
            "value": [1, 2, 3]
        })
        
        result = create_features(df, date_column="date")
        
        assert "year" in result.columns
        assert "month" in result.columns
        assert "dayofweek" in result.columns
        assert result["year"].iloc[0] == 2023
        assert result["month"].iloc[0] == 1
    
    def test_no_date_column(self):
        """Test when no date column is specified."""
        df = pd.DataFrame({
            "value": [1, 2, 3]
        })
        
        result = create_features(df)
        
        assert "year" not in result.columns
    
    def test_one_hot_encoding(self):
        """Test one-hot encoding of categorical variables."""
        df = pd.DataFrame({
            "category": ["A", "B", "A", "C"],
            "value": [1, 2, 3, 4]
        })
        
        result = create_features(df)
        
        # Should create dummy columns
        dummy_cols = [c for c in result.columns if c.startswith("category_")]
        assert len(dummy_cols) > 0
    
    def test_log_transform(self):
        """Test log transform for skewed data."""
        df = pd.DataFrame({
            "skewed": [1, 2, 3, 100, 200, 500],
        })
        
        result = create_features(df)
        
        assert "skewed_log" in result.columns
    
    def test_returns_copy(self):
        """Test that function returns a copy."""
        df = pd.DataFrame({"value": [1, 2, 3]})
        original_cols = list(df.columns)
        
        create_features(df)
        
        assert list(df.columns) == original_cols


class TestCreateAggregationFeatures:
    """Tests for create_aggregation_features function."""
    
    def test_aggregation_features(self):
        """Test aggregation feature creation."""
        df = pd.DataFrame({
            "group": ["A", "A", "B", "B"],
            "value": [10, 20, 30, 40]
        })
        
        result = create_aggregation_features(
            df, 
            group_by_col="group", 
            agg_cols=["value"],
            agg_funcs=["mean", "sum"]
        )
        
        assert "group_value_mean" in result.columns
        assert "group_value_sum" in result.columns
        assert result["group_value_mean"].iloc[0] == 15  # mean of [10, 20]
        assert result["group_value_mean"].iloc[2] == 35  # mean of [30, 40]
