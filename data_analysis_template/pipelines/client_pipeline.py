"""
Author: Abdalrhman Morida
Email: abdalrhman30x@gmail.com
GitHub: https://github.com/Abdalrhman10x
------
Enterprise-ready client pipeline.
"""
import json
import yaml
from pathlib import Path

# Services
from data_analysis_template.services.data_preprocessing.loader import load_csv
from data_analysis_template.services.data_cleaning.cleaner import clean_data
from data_analysis_template.services.feature_engineering.features import create_features
from data_analysis_template.services.analysis.analysis_tools import run_analysis
from data_analysis_template.services.visualization.viz import generate_plots
from data_analysis_template.services.reporting.report_generator import generate_report
from data_analysis_template.services.reporting.storytelling import generate_storytelling_report

# Utilities
from data_analysis_template.services.utils.logger import setup_logger
from data_analysis_template.services.utils.artifact import create_artifact_folder


def run_client_pipeline(data_path: str, artifacts_root: str = "artifacts", config_path: str = "configs/config.yaml") -> Path:
    """
    Runs the client pipeline end-to-end:
    1. Loads raw data
    2. Cleans & preprocesses
    3. Creates features
    4. Runs analysis
    5. Generates visualizations
    6. Generates reports
    7. Saves processed data
    8. Updates metadata & logs
    """
    with open(config_path, "r") as f:
        config = yaml.safe_load(f)

    artifact_path, metadata = create_artifact_folder(
        artifacts_root=artifacts_root,
        data_path=data_path
    )

    log_file = artifact_path / "logs/pipeline.log"
    logger = setup_logger(log_file)
    logger.info(f"Artifact folder created: {artifact_path}")
    logger.info(f"Initial metadata: {metadata}")

    try:
        #1
        logger.info("📥 Step #1: Loading data...")
        df = load_csv(data_path)
        metadata["steps"]["data_loading"] = f"{df.shape[0]} rows, {df.shape[1]} columns"

        #2
        logger.info("🧹 Step #2: Cleaning data...")
        df_clean = clean_data(df)
        metadata["steps"]["data_cleaning"] = f"{df_clean.shape[0]} rows, {df_clean.shape[1]} columns"

        #3
        logger.info("⚙️ Step #3: Creating features...")
        df_features = create_features(df_clean)
        metadata["steps"]["feature_engineering"] = f"{df_features.shape[1]} features"

        #4
        logger.info("📊 Step #4: Running analysis...")
        analysis_results = run_analysis(df_features)
        metadata["key_insights"] = analysis_results.get("key_insights", [])

        #5
        logger.info("📈 Step #5: Generating visualizations...")
        generate_plots(df_features, artifact_path / "figures")

        #6
        logger.info("📄 Step #6: Generating reports...")
        generate_report(df_features, artifact_path / "reports/final_report.md")
        generate_storytelling_report(
            df_features,
            insights_list=metadata["key_insights"],
            figures_dir=artifact_path / "figures",
            output_file=artifact_path / "reports/storytelling_report.md"
        )

        #7
        logger.info("💾 Step #7: Saving processed data...")
        df_features.to_csv(artifact_path / "data/processed/processed_data.csv", index=False)

        #8
        metadata["status"] = "completed"
        logger.info("✅ Pipeline completed successfully!")

    except Exception as e:
        metadata["status"] = "failed"
        metadata["error"] = str(e)
        logger.exception("❌ Pipeline failed!")

    finally:
        metadata_file = artifact_path / "metadata.json"
        with open(metadata_file, "w") as f:
            json.dump(metadata, f, indent=4)
        logger.info(f"Metadata saved at {metadata_file}")

    return artifact_path, metadata