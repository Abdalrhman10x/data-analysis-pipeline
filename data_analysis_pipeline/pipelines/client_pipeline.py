"""
Author: Abdalrhman Morida
Email: abdalrhman30x@gmail.com
GitHub: https://github.com/Abdalrhman10x
------
Generic data analysis pipeline - Works with any tabular dataset.
"""
import json
import yaml
import hashlib
import time
import traceback
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any

# Services
from data_analysis_pipeline.services.data_preprocessing.loader import load_csv
from data_analysis_pipeline.services.data_cleaning.cleaner import clean_data
from data_analysis_pipeline.services.feature_engineering.features import create_features
from data_analysis_pipeline.services.analysis.analysis_tools import run_analysis
from data_analysis_pipeline.services.visualization.viz import generate_plots
from data_analysis_pipeline.services.reporting.report_generator import (
    generate_report,
    generate_storytelling_report
)

# Utilities
from data_analysis_pipeline.services.utils.logger import setup_logger
from data_analysis_pipeline.services.utils.artifact import create_artifact_folder
from data_analysis_pipeline.services.notifications import NotificationService


def run_client_pipeline(
    data_path: str,
    artifacts_root: str = "artifacts",
    config_path: str = "configs/config.yaml",
    date_column: Optional[str] = None,
    target_column: Optional[str] = None,
    business_context: Optional[Dict[str, str]] = None
) -> tuple:
    """
    Runs a generic data analysis pipeline end-to-end.

    Args:
        data_path: Path to input CSV file
        artifacts_root: Root directory for output artifacts
        config_path: Path to configuration YAML file
        date_column: Optional name of date column for time-based features
        target_column: Optional target variable for focused analysis
        business_context: Optional dict with company/project info for reports

    Returns:
        Tuple of (artifact_path, metadata)
    """
    start_time = time.time()

    # Load config
    try:
        with open(config_path, "r") as f:
            config = yaml.safe_load(f)
    except FileNotFoundError:
        config = {}

    artifact_path, metadata = create_artifact_folder(
        artifacts_root=artifacts_root,
        data_path=data_path,
        config=config,
        business_context=business_context
    )

    log_file = artifact_path / "logs/pipeline.log"
    logger = setup_logger(log_file)
    logger.info(f"Artifact folder created: {artifact_path}")
    logger.info(f"Initial metadata: {metadata}")

    # Update metadata with config paths
    metadata["configuration"]["config_path"] = config_path
    metadata["configuration"]["target_column"] = target_column
    metadata["configuration"]["date_column"] = date_column

    # Initialize notification service
    notifier = NotificationService(config)

    # Send pipeline start notification
    notifier.notify_pipeline_start(data_path, metadata)

    try:
        # Step 1: Load data
        logger.info("📥 Step #1: Loading data...")
        df = load_csv(data_path)
        metadata["steps"]["data_loading"] = {
            "status": "completed",
            "rows": df.shape[0],
            "columns": df.shape[1],
            "timestamp": datetime.now().isoformat()
        }
        # Calculate data hash for lineage tracking
        data_hash = hashlib.md5(df.to_csv(index=False).encode()).hexdigest()
        metadata["data_lineage"]["data_hash"] = data_hash
        metadata["data_lineage"]["downstream_outputs"].append(str(artifact_path / "data/processed/processed_data.csv"))
        logger.info(f"  Loaded {df.shape[0]:,} rows × {df.shape[1]} columns")

        # Step 2: Clean data
        logger.info("🧹 Step #2: Cleaning data...")
        df_clean = clean_data(df, config=config)
        metadata["steps"]["data_cleaning"] = {
            "status": "completed",
            "rows_before": df.shape[0],
            "rows_after": df_clean.shape[0],
            "rows_removed": df.shape[0] - df_clean.shape[0],
            "timestamp": datetime.now().isoformat()
        }
        logger.info(f"  After cleaning: {df_clean.shape[0]:,} rows")

        # Step 3: Create features
        logger.info("⚙️ Step #3: Creating features...")
        df_features = create_features(df_clean, date_column=date_column, config=config)
        metadata["steps"]["feature_engineering"] = {
            "status": "completed",
            "features_before": df_clean.shape[1],
            "features_after": df_features.shape[1],
            "features_created": df_features.shape[1] - df_clean.shape[1],
            "timestamp": datetime.now().isoformat()
        }
        logger.info(f"  Created {df_features.shape[1] - df_clean.shape[1]} new features")

        # Step 4: Run analysis
        logger.info("📊 Step #4: Running analysis...")
        analysis_results = run_analysis(df_features, target_col=target_column, config=config)
        metadata["key_insights"] = analysis_results.get("key_insights", [])
        metadata["business_insights"] = analysis_results.get("business_insights", [])
        metadata["recommendations"] = analysis_results.get("actionable_recommendations", [])
        metadata["kpi_summary"] = {
            "identified_kpis": list(analysis_results.get("kpi_summary", {}).keys()),
            "kpi_values": {k: v.get("total", 0) for k, v in analysis_results.get("kpi_summary", {}).items()},
            "alerts": analysis_results.get("risk_assessment", {}).get("critical_alerts", []),
            "opportunities": analysis_results.get("opportunity_analysis", {}).get("summary", {})
        }
        logger.info(f"  Generated {len(analysis_results.get('key_insights', []))} insights")

        # Update data quality in metadata
        dq = analysis_results.get("data_quality", {})
        metadata["data_quality"]["initial_quality_score"] = 100 - dq.get("missing_pct", 0) - dq.get("duplicate_pct", 0)
        metadata["data_quality"]["final_quality_score"] = metadata["data_quality"]["initial_quality_score"]
        metadata["data_quality"]["quality_checks"] = [
            {"check": "missing_data", "status": "pass" if dq.get("missing_pct", 0) < 10 else "fail"},
            {"check": "duplicates", "status": "pass" if dq.get("duplicate_pct", 0) < 5 else "fail"},
            {"check": "data_types", "status": "pass"}
        ]
        metadata["data_quality"]["issues_found"] = dq.get("high_missing_columns", [])

        # Check quality thresholds and notify if breached
        quality_thresholds = config.get('notifications', {}).get('email', {}).get('quality_thresholds', {})
        if quality_thresholds:
            if dq.get("missing_pct", 0) > quality_thresholds.get("missing_data_pct", 10):
                notifier.notify_quality_threshold_breach(dq, quality_thresholds, metadata)
            if dq.get("duplicate_pct", 0) > quality_thresholds.get("duplicate_pct", 5):
                notifier.notify_quality_threshold_breach(dq, quality_thresholds, metadata)

        # Check for anomalies and notify if detected
        anomaly_config = config.get('notifications', {}).get('telegram', {}).get('triggers', {}).get('on_anomaly_detected', False)
        if anomaly_config:
            anomaly_summary = analysis_results.get("anomaly_detection", {}).get("summary", {})
            if anomaly_summary.get("anomaly_rate", 0) > 5:
                notifier.notify_anomaly_detected(anomaly_summary, metadata)

        # Step 5: Generate visualizations
        logger.info("📈 Step #5: Generating visualizations...")
        plot_paths = generate_plots(df_features, artifact_path / "figures", config=config)
        metadata["artifacts"]["visualizations"] = [str(p) for p in plot_paths]
        logger.info(f"  Created {len(plot_paths)} visualizations")

        # Step 6: Generate reports
        logger.info("📄 Step #6: Generating reports...")
        report_path = generate_report(
            df_features,
            artifact_path / "reports/final_report.md",
            analysis_results=analysis_results,
            config=config,
            business_context=business_context
        )
        storytelling_path = generate_storytelling_report(
            df_features,
            insights_list=metadata["key_insights"] + metadata.get("business_insights", []),
            figures_dir=artifact_path / "figures",
            output_file=artifact_path / "reports/storytelling_report.md",
            analysis_results=analysis_results,
            config=config,
            business_context=business_context
        )
        metadata["artifacts"]["reports"] = [str(report_path), str(storytelling_path)]
        logger.info("  Generated 2 reports")

        # Step 7: Save processed data
        logger.info("💾 Step #7: Saving processed data...")
        processed_data_path = artifact_path / "data/processed/processed_data.csv"
        df_features.to_csv(processed_data_path, index=False)
        metadata["artifacts"]["processed_data"] = [str(processed_data_path)]

        # Step 8: Save analysis results (comprehensive business-value JSON)
        logger.info("💾 Step #8: Saving analysis results...")
        analysis_results_path = artifact_path / "analysis_results.json"
        with open(analysis_results_path, "w") as f:
            json.dump(analysis_results, f, indent=2, default=str)
        metadata["artifacts"]["analysis_results"] = str(analysis_results_path)

        # Mark completion
        end_time = time.time()
        metadata["execution"]["completed_at"] = datetime.now().isoformat()
        metadata["execution"]["duration_seconds"] = round(end_time - start_time, 2)
        metadata["status"] = "completed"

        # Update audit trail
        metadata["audit"]["last_modified_by"] = "pipeline"
        metadata["audit"]["last_modified_at"] = datetime.now().isoformat()
        metadata["audit"]["change_log"].append({
            "timestamp": datetime.now().isoformat(),
            "action": "pipeline_completed",
            "status": "success"
        })

        logger.info("✅ Pipeline completed successfully!")

        # Send completion notification
        notifier.notify_pipeline_completion(artifact_path, analysis_results, metadata)

    except Exception as e:
        metadata["status"] = "failed"
        metadata["error"] = str(e)
        metadata["error_traceback"] = traceback.format_exc()
        metadata["execution"]["completed_at"] = datetime.now().isoformat()
        metadata["execution"]["duration_seconds"] = round(time.time() - start_time, 2)
        metadata["audit"]["change_log"].append({
            "timestamp": datetime.now().isoformat(),
            "action": "pipeline_failed",
            "status": "failed",
            "error": str(e)
        })
        logger.exception(f"❌ Pipeline failed: {e}")

        # Send failure notification
        notifier.notify_pipeline_failure(str(e), metadata)

    finally:
        metadata_file = artifact_path / "metadata.json"
        with open(metadata_file, "w") as f:
            json.dump(metadata, f, indent=2, default=str)
        metadata["artifacts"]["metadata"] = str(metadata_file)
        logger.info(f"Metadata saved at {metadata_file}")

    return artifact_path, metadata