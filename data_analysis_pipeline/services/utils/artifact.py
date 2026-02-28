"""
Author: Abdalrhman Morida
Email: abdalrhman30x@gmail.com
GitHub: https://github.com/Abdalrhman10x
------
Utility to create artifact folders and manage files.
"""
from pathlib import Path
from datetime import datetime
import os
import platform
from typing import Optional, Dict, Any


def create_artifact_folder(
    artifacts_root: str = "artifacts",
    subfolders=None,
    data_path: str = None,
    config: Optional[Dict[str, Any]] = None,
    business_context: Optional[Dict[str, str]] = None
):
    """
    Create artifact folder structure with comprehensive metadata for business tracking.

    Args:
        artifacts_root: Root directory for artifacts
        subfolders: List of subfolder names to create
        data_path: Path to source data file
        config: Pipeline configuration dictionary
        business_context: Business context (company, project, stakeholders)

    Returns:
        Tuple of (output_path, metadata)
    """
    if subfolders is None:
        subfolders = ["data/raw", "data/processed", "figures", "models", "reports", "logs"]

    timestamp = datetime.now().strftime("%Y-%m-%d_%Hh-%Mm")
    folder_name = f"artifact_{timestamp}"
    output_path = Path(artifacts_root) / folder_name
    output_path.mkdir(parents=True, exist_ok=True)

    for subfolder in subfolders:
        (output_path / subfolder).mkdir(parents=True, exist_ok=True)

    # Comprehensive metadata for business value
    metadata = {
        # Pipeline identification
        "pipeline_info": {
            "pipeline_id": f"pipeline_{timestamp}",
            "pipeline_name": "Data Analysis Pipeline",
            "version": "2.0.0",
            "description": "Automated comprehensive data analysis and business intelligence pipeline"
        },

        # Execution tracking
        "execution": {
            "timestamp": timestamp,
            "started_at": datetime.now().isoformat(),
            "completed_at": None,
            "status": "running",
            "duration_seconds": None,
            "execution_environment": {
                "python_version": platform.python_version(),
                "os": platform.system(),
                "os_version": platform.version(),
                "machine": platform.machine(),
                "processor": platform.processor()
            }
        },

        # Data lineage - critical for business traceability
        "data_lineage": {
            "source_data_path": data_path,
            "source_data_name": Path(data_path).name if data_path else None,
            "source_data_size_bytes": Path(data_path).stat().st_size if data_path and Path(data_path).exists() else None,
            "source_data_modified": datetime.fromtimestamp(Path(data_path).stat().st_mtime).isoformat() if data_path and Path(data_path).exists() else None,
            "data_ingestion_timestamp": datetime.now().isoformat(),
            "data_hash": None,  # Will be populated after loading
            "upstream_dependencies": [],
            "downstream_outputs": []
        },

        # Business context for stakeholder tracking
        "business_context": {
            "company": business_context.get("company", "Organization") if business_context else "Organization",
            "project": business_context.get("project", "Data Analysis") if business_context else "Data Analysis",
            "department": business_context.get("department", None) if business_context else None,
            "stakeholders": business_context.get("stakeholders", []) if business_context else [],
            "business_objectives": business_context.get("objectives", []) if business_context else []
        },

        # Pipeline configuration snapshot
        "configuration": {
            "config_path": None,
            "config_snapshot": config or {},
            "target_column": None,
            "date_column": None,
            "feature_flags": {
                "data_cleaning": True,
                "feature_engineering": True,
                "statistical_analysis": True,
                "visualization": True,
                "reporting": True
            }
        },

        # Data quality tracking (populated during pipeline)
        "data_quality": {
            "initial_quality_score": None,
            "final_quality_score": None,
            "quality_checks": [],
            "issues_found": [],
            "remediation_actions": []
        },

        # Pipeline steps with detailed tracking
        "steps": {},

        # Business insights (populated during analysis)
        "key_insights": [],
        "business_insights": [],
        "recommendations": [],

        # KPIs and metrics summary (populated during analysis)
        "kpi_summary": {
            "identified_kpis": [],
            "kpi_values": {},
            "alerts": [],
            "opportunities": []
        },

        # Resource utilization
        "resource_utilization": {
            "memory_usage_mb": None,
            "cpu_usage_percent": None,
            "disk_usage_mb": None
        },

        # Output artifacts tracking
        "artifacts": {
            "reports": [],
            "visualizations": [],
            "models": [],
            "processed_data": [],
            "analysis_results": None,
            "metadata": None
        },

        # Audit trail
        "audit": {
            "created_by": os.environ.get("USER", "unknown"),
            "created_at": datetime.now().isoformat(),
            "last_modified_by": None,
            "last_modified_at": None,
            "change_log": []
        }
    }

    return output_path, metadata