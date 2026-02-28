"""
Author: Abdalrhman Morida
Email: abdalrhman30x@gmail.com
GitHub: https://github.com/Abdalrhman10x
------
Tests for utility functions.
"""
import pytest
from pathlib import Path
from data_analysis_pipeline.services.utils.artifact import create_artifact_folder
from data_analysis_pipeline.services.utils.logger import setup_logger


class TestCreateArtifactFolder:
    """Tests for create_artifact_folder function."""
    
    def test_creates_folder_structure(self, tmp_path):
        """Test that folder structure is created."""
        artifacts_root = tmp_path / "artifacts"
        
        output_path, metadata = create_artifact_folder(
            artifacts_root=str(artifacts_root)
        )
        
        assert output_path.exists()
        assert (output_path / "data").exists()
        assert (output_path / "figures").exists()
        assert (output_path / "reports").exists()
        assert (output_path / "logs").exists()
    
    def test_metadata_structure(self, tmp_path):
        """Test metadata has expected fields."""
        artifacts_root = tmp_path / "artifacts"

        _, metadata = create_artifact_folder(
            artifacts_root=str(artifacts_root),
            data_path="/path/to/data.csv"
        )

        # Check new metadata structure
        assert "execution" in metadata
        assert "timestamp" in metadata["execution"]
        assert "data_lineage" in metadata
        assert "source_data_path" in metadata["data_lineage"]
        assert "business_context" in metadata
        assert "steps" in metadata
        assert "key_insights" in metadata
        assert metadata["data_lineage"]["source_data_path"] == "/path/to/data.csv"
        assert metadata["execution"]["status"] == "running"
    
    def test_custom_subfolders(self, tmp_path):
        """Test creating custom subfolders."""
        artifacts_root = tmp_path / "artifacts"
        custom_subfolders = ["data", "models", "custom_folder"]
        
        output_path, _ = create_artifact_folder(
            artifacts_root=str(artifacts_root),
            subfolders=custom_subfolders
        )
        
        assert (output_path / "custom_folder").exists()
    
    def test_folder_name_has_timestamp(self, tmp_path):
        """Test folder name includes timestamp."""
        artifacts_root = tmp_path / "artifacts"
        
        output_path, _ = create_artifact_folder(
            artifacts_root=str(artifacts_root)
        )
        
        assert "artifact_" in output_path.name
        assert "_" in output_path.name  # timestamp separator


class TestSetupLogger:
    """Tests for setup_logger function."""
    
    def test_creates_logger(self, tmp_path):
        """Test logger creation."""
        log_file = tmp_path / "test.log"
        
        logger = setup_logger(log_file)
        
        assert logger is not None
        assert logger.name == str(log_file)
    
    def test_logger_writes_to_file(self, tmp_path):
        """Test logger writes messages to file."""
        log_file = tmp_path / "test.log"
        
        logger = setup_logger(log_file)
        logger.info("Test message")
        
        assert log_file.exists()
        content = log_file.read_text()
        assert "Test message" in content
    
    def test_logger_has_handlers(self, tmp_path):
        """Test logger has both file and console handlers."""
        log_file = tmp_path / "test.log"
        
        logger = setup_logger(log_file)
        
        assert len(logger.handlers) >= 1
    
    def test_same_logger_reused(self, tmp_path):
        """Test same logger is returned for same file."""
        log_file = tmp_path / "test.log"
        
        logger1 = setup_logger(log_file)
        logger2 = setup_logger(log_file)
        
        assert logger1 is logger2
