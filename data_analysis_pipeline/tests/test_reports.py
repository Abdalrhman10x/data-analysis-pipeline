"""
Author: Abdalrhman Morida
Email: abdalrhman30x@gmail.com
GitHub: https://github.com/Abdalrhman10x
------
Tests for reporting functionality.
"""
import pytest
import pandas as pd
from pathlib import Path
from data_analysis_pipeline.services.reporting.report_generator import (
    generate_report,
    generate_storytelling_report
)


class TestGenerateReport:
    """Tests for generate_report function."""

    def test_generate_report_creates_file(self, tmp_path):
        """Test that report file is created."""
        df = pd.DataFrame({
            "a": [1, 2, 3],
            "b": ["x", "y", "z"]
        })
        output_file = tmp_path / "report.md"
        config = {}

        result_path = generate_report(df, output_file, config=config)

        assert result_path.exists()
        assert result_path.suffix == ".md"

    def test_generate_report_content(self, tmp_path):
        """Test report contains expected sections."""
        df = pd.DataFrame({
            "a": [1, 2, 3, 4, 5],
            "category": ["X", "Y", "X", "Y", "X"]
        })
        output_file = tmp_path / "report.md"
        config = {}

        generate_report(df, output_file, config=config)
        content = output_file.read_text()

        # Check for new business-focused sections
        assert "Executive Summary" in content or "📋 Executive Summary" in content
        assert "Data Quality" in content or "🔍 Data Quality" in content
        assert "Statistics" in content or "📈 Detailed Statistics" in content
        assert "Recommendations" in content or "💡 Business Recommendations" in content

    def test_generate_report_with_missing_values(self, tmp_path):
        """Test report handles missing values."""
        df = pd.DataFrame({
            "a": [1, None, 3],
            "b": [4, 5, 6]
        })
        output_file = tmp_path / "report.md"
        config = {}

        generate_report(df, output_file, config=config)
        content = output_file.read_text()

        assert "Missing" in content or "missing" in content


class TestGenerateStorytellingReport:
    """Tests for generate_storytelling_report function."""

    def test_storytelling_report_creates_file(self, tmp_path):
        """Test that storytelling report file is created."""
        df = pd.DataFrame({"a": [1, 2, 3]})
        figures_dir = tmp_path / "figures"
        figures_dir.mkdir()
        output_file = tmp_path / "story.md"
        config = {}

        result_path = generate_storytelling_report(
            df,
            insights_list=["Insight 1", "Insight 2"],
            figures_dir=figures_dir,
            output_file=output_file,
            config=config
        )
        
        assert result_path.exists()
    
    def test_storytelling_report_includes_insights(self, tmp_path):
        """Test that insights are included in report."""
        df = pd.DataFrame({"a": [1, 2, 3]})
        figures_dir = tmp_path / "figures"
        figures_dir.mkdir()
        output_file = tmp_path / "story.md"
        config = {}

        generate_storytelling_report(
            df,
            insights_list=["Key insight about data", "Another finding"],
            figures_dir=figures_dir,
            output_file=output_file,
            config=config
        )

        content = output_file.read_text()
        assert "Key insight about data" in content
        assert "Key Insights" in content

    def test_storytelling_report_structure(self, tmp_path):
        """Test report has expected structure."""
        df = pd.DataFrame({"a": [1, 2, 3]})
        figures_dir = tmp_path / "figures"
        figures_dir.mkdir()
        output_file = tmp_path / "story.md"
        config = {}

        generate_storytelling_report(
            df,
            insights_list=["Insight 1"],
            figures_dir=figures_dir,
            output_file=output_file,
            config=config
        )

        content = output_file.read_text()
        # Check for new executive storytelling structure
        assert "Executive" in content or "Bottom Line" in content
        assert "Key Insights" in content or "What the Data" in content
        assert "Recommended Actions" in content or "Actions" in content
        assert "Action Plan" in content
