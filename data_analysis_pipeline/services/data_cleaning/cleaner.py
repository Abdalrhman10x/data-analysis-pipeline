"""
Author: Abdalrhman Morida
Email: abdalrhman30x@gmail.com
GitHub: https://github.com/Abdalrhman10x
------
Data cleaning utilities.
"""
import pandas as pd
import numpy as np
from typing import List, Optional, Dict, Any


def clean_data(
    df: pd.DataFrame,
    config: Optional[Dict[str, Any]] = None
) -> pd.DataFrame:
    """
    Clean a DataFrame by handling missing values, duplicates, and data types.
    
    Args:
        df: Input DataFrame
        config: Configuration dictionary (optional, uses defaults if not provided)
        
    Returns:
        Cleaned DataFrame
    """
    # Load config or use defaults
    if config is None:
        config = {}
    
    preprocessing_config = config.get("data_preprocessing", {})
    
    drop_duplicates = preprocessing_config.get("drop_duplicates", True)
    fill_numeric = preprocessing_config.get("fill_numeric", "median")
    fill_categorical = preprocessing_config.get("fill_categorical", "mode")
    drop_missing_threshold = preprocessing_config.get("drop_missing_threshold", 0.5)
    df = df.copy()
    
    # Remove duplicates
    if drop_duplicates:
        df = df.drop_duplicates()
    
    # Drop columns with too many missing values
    missing_ratio = df.isnull().sum() / len(df)
    cols_to_drop = missing_ratio[missing_ratio > drop_missing_threshold].index.tolist()
    if cols_to_drop:
        df = df.drop(columns=cols_to_drop)
    
    # Separate numeric and categorical columns
    numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns
    categorical_cols = df.select_dtypes(include=['object', 'category']).columns
    
    # Fill numeric missing values
    for col in numeric_cols:
        if df[col].isnull().any():
            if fill_numeric == "mean":
                df[col] = df[col].fillna(df[col].mean())
            elif fill_numeric == "median":
                df[col] = df[col].fillna(df[col].median())
            elif fill_numeric == "zero":
                df[col] = df[col].fillna(0)
    
    # Fill categorical missing values
    for col in categorical_cols:
        if df[col].isnull().any():
            if fill_categorical == "mode":
                mode_result = df[col].mode()
                fill_value = mode_result.iloc[0] if len(mode_result) > 0 else "Unknown"
                df[col] = df[col].fillna(fill_value)
            elif fill_categorical == "missing":
                df[col] = df[col].fillna("Missing")
    
    return df


def remove_outliers(
    df: pd.DataFrame,
    columns: Optional[List[str]] = None,
    method: str = "iqr",
    multiplier: float = 1.5,
    config: Optional[Dict[str, Any]] = None
) -> pd.DataFrame:
    """
    Remove outliers from specified columns.

    Args:
        df: Input DataFrame
        columns: List of columns to check for outliers (default: all numeric)
        method: Outlier detection method ('iqr' or 'zscore')
        multiplier: IQR multiplier or Z-score threshold
        config: Configuration dictionary (overrides method/multiplier if provided)

    Returns:
        DataFrame with outliers removed
    """
    # Load config or use defaults
    if config is None:
        config = {}
    
    preprocessing_config = config.get("data_preprocessing", {})
    
    # Config overrides parameters
    method = preprocessing_config.get("outlier_method", method)
    multiplier = preprocessing_config.get("outlier_multiplier", multiplier)
    
    df = df.copy()

    if columns is None:
        columns = df.select_dtypes(include=['int64', 'float64']).columns.tolist()

    if method == "iqr":
        for col in columns:
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - multiplier * IQR
            upper_bound = Q3 + multiplier * IQR
            df = df[(df[col] >= lower_bound) & (df[col] <= upper_bound)]

    elif method == "zscore":
        from scipy import stats
        z_scores = np.abs(stats.zscore(df[columns].dropna()))
        df = df[(z_scores < multiplier).all(axis=1)]

    return df
