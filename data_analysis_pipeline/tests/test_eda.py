"""
Author: Abdalrhman Morida
Email: abdalrhman30x@gmail.com
GitHub: https://github.com/Abdalrhman10x
------
Tests for analysis functionality.
"""
import pytest
import pandas as pd
import numpy as np
from data_analysis_pipeline.services.analysis.analysis_tools import (
    run_analysis,
    find_high_correlations,
    compare_groups
)


class TestRunAnalysis:
    """Tests for run_analysis function."""
    
    def test_run_analysis_basic(self):
        """Test basic analysis execution."""
        df = pd.DataFrame({
            "a": [1, 2, 3, 4, 5],
            "b": [2, 4, 6, 8, 10],
            "category": ["X", "Y", "X", "Y", "X"]
        })
        
        result = run_analysis(df)
        
        assert "summary_stats" in result
        assert "correlations" in result
        assert "key_insights" in result
        assert "data_quality" in result
    
    def test_key_insights_generated(self):
        """Test that insights are generated."""
        df = pd.DataFrame({
            "a": [1, 2, 3, 4, 5],
            "b": [5, 4, 3, 2, 1]
        })
        
        result = run_analysis(df)
        
        assert len(result["key_insights"]) > 0
    
    def test_data_quality_metrics(self):
        """Test data quality metrics."""
        df = pd.DataFrame({
            "a": [1, 2, None, 4],
            "b": [5, 6, 7, 8]
        })
        
        result = run_analysis(df)
        
        assert result["data_quality"]["total_rows"] == 4
        assert result["data_quality"]["total_columns"] == 2


class TestFindHighCorrelations:
    """Tests for find_high_correlations function."""
    
    def test_find_high_correlations(self):
        """Test finding highly correlated pairs."""
        df = pd.DataFrame({
            "a": [1, 2, 3, 4, 5],
            "b": [2, 4, 6, 8, 10],  # Perfect correlation
            "c": [5, 3, 1, -1, -3]  # Negative correlation
        })
        corr_matrix = df.corr()
        
        result = find_high_correlations(corr_matrix, threshold=0.9)
        
        assert len(result) >= 1
        assert any(r["correlation"] == 1.0 for r in result)
    
    def test_no_high_correlations(self):
        """Test when no high correlations exist."""
        df = pd.DataFrame({
            "a": [1, 2, 3, 4, 5],
            "b": [5, 3, 4, 2, 1]
        })
        corr_matrix = df.corr()
        
        result = find_high_correlations(corr_matrix, threshold=0.99)
        
        assert len(result) == 0


class TestCompareGroups:
    """Tests for compare_groups function."""
    
    def test_compare_groups_basic(self):
        """Test basic group comparison."""
        df = pd.DataFrame({
            "group": ["A", "A", "B", "B"],
            "value": [10, 20, 30, 40]
        })

        result = compare_groups(df, "group", "value")

        assert "group_statistics" in result
        assert len(result["group_statistics"]) == 2
        assert result["group_statistics"][0]["mean"] == 15.0  # mean of group A
        assert result["group_statistics"][1]["mean"] == 35.0  # mean of group B
    
    def test_compare_groups_insufficient_groups(self):
        """Test with only one group."""
        df = pd.DataFrame({
            "group": ["A", "A", "A"],
            "value": [10, 20, 30]
        })
        
        result = compare_groups(df, "group", "value")
        
        assert "error" in result
