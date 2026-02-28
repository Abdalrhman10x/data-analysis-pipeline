"""
Author: Abdalrhman Morida
Email: abdalrhman30x@gmail.com
GitHub: https://github.com/Abdalrhman10x
------
Feature engineering utilities - Generic for any dataset.
"""
import pandas as pd
import numpy as np
from typing import List, Optional, Dict, Any


def create_features(
    df: pd.DataFrame,
    date_column: Optional[str] = None,
    config: Optional[Dict[str, Any]] = None
) -> pd.DataFrame:
    """
    Create common derived features from a DataFrame.

    Args:
        df: Input DataFrame
        date_column: Name of date column for time-based features
        config: Configuration dictionary

    Returns:
        DataFrame with additional features
    """
    # Load config or use defaults
    if config is None:
        config = {}
    
    fe_config = config.get("feature_engineering", {})
    
    # Check if feature engineering is enabled
    if not fe_config.get("enabled", True):
        return df.copy()
    
    create_date_features = fe_config.get("create_date_features", True)
    create_log_transforms = fe_config.get("create_log_transforms", True)
    log_transform_threshold = fe_config.get("log_transform_threshold", 1.0)
    create_bins = fe_config.get("create_bins", True)
    one_hot_encode = fe_config.get("one_hot_encode", True)
    max_categories = fe_config.get("max_categories_for_encoding", 10)
    
    df = df.copy()

    # Extract numeric and categorical columns
    numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns.tolist()
    categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()

    # Date-based features
    if date_column and date_column in df.columns and create_date_features:
        df[date_column] = pd.to_datetime(df[date_column])
        df['year'] = df[date_column].dt.year
        df['month'] = df[date_column].dt.month
        df['day'] = df[date_column].dt.day
        df['dayofweek'] = df[date_column].dt.dayofweek
        df['quarter'] = df[date_column].dt.quarter
        df['is_weekend'] = (df['dayofweek'] >= 5).astype(int)
    
    # Log transform for skewed numeric columns
    for col in numeric_cols:
        if df[col].min() > 0 and df[col].skew() > 1:
            df[f'{col}_log'] = np.log1p(df[col])
    
    # Binning for numeric columns with wide ranges
    for col in numeric_cols:
        if df[col].nunique() > 10 and len(df) > 50:
            df[f'{col}_bin'] = pd.qcut(df[col], q=4, labels=['Q1', 'Q2', 'Q3', 'Q4'], duplicates='drop')
    
    # One-hot encode categorical variables with few unique values
    for col in categorical_cols:
        if df[col].nunique() <= 10:
            dummies = pd.get_dummies(df[col], prefix=col, drop_first=True)
            df = pd.concat([df, dummies], axis=1)
    
    return df


def create_aggregation_features(
    df: pd.DataFrame,
    group_by_col: str,
    agg_cols: List[str],
    agg_funcs: List[str] = ['mean', 'sum', 'count']
) -> pd.DataFrame:
    """
    Create aggregation features grouped by a column.
    
    Args:
        df: Input DataFrame
        group_by_col: Column to group by
        agg_cols: Columns to aggregate
        agg_funcs: Aggregation functions to apply
        
    Returns:
        DataFrame with aggregation features added
    """
    df = df.copy()
    
    agg_dict = {col: agg_funcs for col in agg_cols}
    grouped = df.groupby(group_by_col)[agg_cols].agg(agg_funcs)
    
    # Flatten column names
    grouped.columns = [f'{group_by_col}_{col}_{func}' for col, func in grouped.columns]
    
    # Merge back to original DataFrame
    df = df.merge(grouped.reset_index(), on=group_by_col, how='left')
    
    return df
