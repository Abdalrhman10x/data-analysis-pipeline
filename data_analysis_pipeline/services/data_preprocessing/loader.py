"""
Author: Abdalrhman Morida
Email: abdalrhman30x@gmail.com
GitHub: https://github.com/Abdalrhman10x
------
Data loading utilities.
"""
import pandas as pd
from pathlib import Path
from typing import Union


def load_csv(file_path: Union[str, Path]) -> pd.DataFrame:
    """
    Load a CSV file into a pandas DataFrame.
    
    Args:
        file_path: Path to the CSV file
        
    Returns:
        pandas DataFrame with loaded data
        
    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If file is empty
    """
    file_path = Path(file_path)
    
    if not file_path.exists():
        raise FileNotFoundError(f"Data file not found: {file_path}")
    
    df = pd.read_csv(file_path)
    
    if df.empty:
        raise ValueError(f"File is empty: {file_path}")
    
    return df


def load_excel(file_path: Union[str, Path], sheet_name: str = 0) -> pd.DataFrame:
    """
    Load an Excel file into a pandas DataFrame.
    
    Args:
        file_path: Path to the Excel file
        sheet_name: Sheet name or index to load
        
    Returns:
        pandas DataFrame with loaded data
    """
    file_path = Path(file_path)
    
    if not file_path.exists():
        raise FileNotFoundError(f"Excel file not found: {file_path}")
    
    return pd.read_excel(file_path, sheet_name=sheet_name)
