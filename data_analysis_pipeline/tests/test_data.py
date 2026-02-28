"""
Author: Abdalrhman Morida
Email: abdalrhman30x@gmail.com
GitHub: https://github.com/Abdalrhman10x
------
Tests for data loading functionality.
"""
import pytest
import pandas as pd
from pathlib import Path
from data_analysis_pipeline.services.data_preprocessing.loader import load_csv, load_excel


class TestLoadCsv:
    """Tests for load_csv function."""
    
    def test_load_csv_valid_file(self, tmp_path):
        """Test loading a valid CSV file."""
        csv_path = tmp_path / "test.csv"
        csv_path.write_text("a,b,c\n1,2,3\n4,5,6")
        
        df = load_csv(csv_path)
        
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 2
        assert list(df.columns) == ["a", "b", "c"]
    
    def test_load_csv_file_not_found(self):
        """Test loading a non-existent file raises error."""
        with pytest.raises(FileNotFoundError):
            load_csv("/nonexistent/path/file.csv")
    
    def test_load_csv_empty_file(self, tmp_path):
        """Test loading an empty CSV file raises error."""
        csv_path = tmp_path / "empty.csv"
        csv_path.write_text("")
        
        with pytest.raises(Exception):  # Empty file or parse error
            load_csv(csv_path)


class TestLoadExcel:
    """Tests for load_excel function."""
    
    def test_load_excel_file_not_found(self):
        """Test loading a non-existent Excel file raises error."""
        with pytest.raises(FileNotFoundError):
            load_excel("/nonexistent/path/file.xlsx")
