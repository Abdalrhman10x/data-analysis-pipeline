"""
Author: Abdalrhman Morida
Email: abdalrhman30x@gmail.com
GitHub: https://github.com/Abdalrhman10x
------
Tests for data cleaning functionality.
"""
import pytest
import pandas as pd
import numpy as np
from data_analysis_pipeline.services.data_cleaning.cleaner import clean_data, remove_outliers


class TestCleanData:
    """Tests for clean_data function."""
    
    def test_remove_duplicates(self):
        """Test duplicate removal."""
        df = pd.DataFrame({
            "a": [1, 1, 2],
            "b": [3, 3, 4]
        })
        
        config = {"data_preprocessing": {"drop_duplicates": True}}
        result = clean_data(df, config=config)
        
        assert len(result) == 2
    
    def test_fill_numeric_median(self):
        """Test filling numeric missing values with median."""
        df = pd.DataFrame({
            "a": [1.0, 2.0, np.nan, 4.0],
            "b": [5.0, 6.0, 7.0, 8.0]
        })
        
        config = {"data_preprocessing": {"fill_numeric": "median"}}
        result = clean_data(df, config=config)
        
        assert result["a"].isnull().sum() == 0
        assert result["a"].iloc[2] == 2.0  # median of [1, 2, 4]
    
    def test_fill_numeric_mean(self):
        """Test filling numeric missing values with mean."""
        df = pd.DataFrame({
            "a": [1.0, 2.0, np.nan, 3.0],
        })
        
        config = {"data_preprocessing": {"fill_numeric": "mean"}}
        result = clean_data(df, config=config)
        
        assert result["a"].iloc[2] == 2.0  # mean of [1, 2, 3]
    
    def test_fill_categorical_mode(self):
        """Test filling categorical missing values with mode."""
        df = pd.DataFrame({
            "category": ["A", "A", "B", None, "A"],
        })
        
        config = {"data_preprocessing": {"fill_categorical": "mode", "drop_duplicates": False}}
        result = clean_data(df, config=config)
        
        assert result["category"].isnull().sum() == 0
        assert "A" in result["category"].values
    
    def test_drop_high_missing_columns(self):
        """Test dropping columns with high missing percentage."""
        df = pd.DataFrame({
            "a": [1.0, np.nan, np.nan, np.nan],  # 75% missing
            "b": [1.0, 2.0, 3.0, 4.0],
        })
        
        config = {"data_preprocessing": {"drop_missing_threshold": 0.5}}
        result = clean_data(df, config=config)
        
        assert "a" not in result.columns
        assert "b" in result.columns
    
    def test_returns_copy(self):
        """Test that function returns a copy, not modifying original."""
        df = pd.DataFrame({"a": [1.0, np.nan, 3.0]})
        original_nulls = df["a"].isnull().sum()
        
        clean_data(df)
        
        assert df["a"].isnull().sum() == original_nulls


class TestRemoveOutliers:
    """Tests for remove_outliers function."""
    
    def test_remove_outliers_iqr(self):
        """Test outlier removal using IQR method."""
        df = pd.DataFrame({
            "a": [1, 2, 3, 4, 5, 100],  # 100 is outlier
        })
        
        config = {"data_preprocessing": {"outlier_method": "iqr", "outlier_multiplier": 1.5}}
        result = remove_outliers(df, config=config)
        
        assert 100 not in result["a"].values
        assert len(result) < len(df)
    
    def test_remove_outliers_no_outliers(self):
        """Test when no outliers exist."""
        df = pd.DataFrame({
            "a": [1, 2, 3, 4, 5],
        })
        
        config = {"data_preprocessing": {"outlier_method": "iqr"}}
        result = remove_outliers(df, config=config)
        
        assert len(result) == len(df)
