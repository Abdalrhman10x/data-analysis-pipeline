"""
Author: Abdalrhman Morida
Email: abdalrhman30x@gmail.com
GitHub: https://github.com/Abdalrhman10x
------
Tests for visualization functionality.
"""
import pytest
import pandas as pd
from pathlib import Path
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
from data_analysis_pipeline.services.visualization.viz import generate_plots, plot_time_series


class TestGeneratePlots:
    """Tests for generate_plots function."""
    
    def test_generate_plots_creates_files(self, tmp_path):
        """Test that plot files are created."""
        df = pd.DataFrame({
            "a": [1, 2, 3, 4, 5],
            "b": [5, 4, 3, 2, 1]
        })
        output_dir = tmp_path / "figures"
        
        result = generate_plots(df, output_dir)
        
        assert len(result) > 0
        for plot_path in result:
            assert plot_path.exists()
            assert plot_path.suffix == ".png"
    
    def test_generates_correlation_heatmap(self, tmp_path):
        """Test correlation heatmap is generated for multiple numeric columns."""
        df = pd.DataFrame({
            "a": [1, 2, 3, 4, 5],
            "b": [2, 4, 6, 8, 10],
            "c": [1, 1, 2, 2, 3]
        })
        output_dir = tmp_path / "figures"
        
        result = generate_plots(df, output_dir)
        
        heatmap_path = output_dir / "correlation_heatmap.png"
        assert heatmap_path.exists()
    
    def test_generates_distribution_plots(self, tmp_path):
        """Test distribution plots are generated."""
        df = pd.DataFrame({
            "value": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        })
        output_dir = tmp_path / "figures"
        
        result = generate_plots(df, output_dir)
        
        dist_plots = [p for p in result if "dist" in p.name]
        assert len(dist_plots) > 0
    
    def test_generates_summary_stats_table(self, tmp_path):
        """Test summary statistics table is generated."""
        df = pd.DataFrame({
            "a": [1, 2, 3],
            "b": [4, 5, 6]
        })
        output_dir = tmp_path / "figures"
        
        result = generate_plots(df, output_dir)
        
        summary_path = output_dir / "summary_stats.png"
        assert summary_path.exists()


class TestPlotTimeSeries:
    """Tests for plot_time_series function."""
    
    def test_time_series_plot(self, tmp_path):
        """Test time series plot creation."""
        df = pd.DataFrame({
            "date": ["2023-01-01", "2023-01-02", "2023-01-03"],
            "value": [10, 20, 15]
        })
        output_path = tmp_path / "timeseries.png"
        
        result_path = plot_time_series(df, "date", "value", output_path)
        
        assert result_path.exists()
        assert result_path.suffix == ".png"
