"""
Author: Abdalrhman Morida
Email: abdalrhman30x@gmail.com
GitHub: https://github.com/Abdalrhman10x
------
Enhanced Business Intelligence Pipeline
Integrates: Alerts, Insight Tracking, NLG, ROI Calculation
"""
import json
import yaml
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime

# Core pipeline services
from data_analysis_pipeline.services.data_preprocessing.loader import load_csv
from data_analysis_pipeline.services.data_cleaning.cleaner import clean_data
from data_analysis_pipeline.services.feature_engineering.features import create_features
from data_analysis_pipeline.services.analysis.analysis_tools import run_analysis
from data_analysis_pipeline.services.visualization.viz import generate_plots
from data_analysis_pipeline.services.reporting.report_generator import generate_report, generate_storytelling_report
from data_analysis_pipeline.services.utils.logger import setup_logger
from data_analysis_pipeline.services.utils.artifact import create_artifact_folder

# Value-added services
from data_analysis_pipeline.services.alerts.alert_system import BusinessAlertSystem
from data_analysis_pipeline.services.tracking.insight_tracker import InsightTracker
from data_analysis_pipeline.services.nlp.natural_language import NaturalLanguageGenerator
from data_analysis_pipeline.services.roi.roi_calculator import ROICalculator


def run_enhanced_pipeline(
    data_path: str,
    artifacts_root: str = "artifacts",
    config_path: str = "configs/config.yaml",
    date_column: Optional[str] = None,
    target_column: Optional[str] = None,
    business_context: Optional[Dict[str, str]] = None,
    enable_alerts: bool = True,
    enable_tracking: bool = True,
    enable_nlg: bool = True,
    enable_roi: bool = True,
    industry_template: Optional[str] = None
) -> tuple:
    """
    Run enhanced data analysis pipeline with business value features.
    
    Args:
        data_path: Path to input CSV file
        artifacts_root: Root directory for output artifacts
        config_path: Path to configuration YAML file
        date_column: Optional name of date column for time-based features
        target_column: Optional target variable for focused analysis
        business_context: Optional dict with company/project info
        enable_alerts: Enable business alert system
        enable_tracking: Enable insight-to-action tracking
        enable_nlg: Enable natural language generation
        enable_roi: Enable ROI calculation
        industry_template: Optional industry template name
        
    Returns:
        Tuple of (artifact_path, metadata, value_services)
    """
    # Load configuration
    config = _load_config(config_path, industry_template)
    
    # Create artifact folder
    artifact_path, metadata = create_artifact_folder(
        artifacts_root=artifacts_root,
        data_path=data_path,
        business_context=business_context,
        config=config
    )
    
    # Initialize logger
    log_file = artifact_path / "logs/pipeline.log"
    logger = setup_logger(log_file)
    logger.info(f"Enhanced pipeline started")
    logger.info(f"Artifact folder: {artifact_path}")
    
    # Initialize value-added services
    value_services = {}
    
    if enable_alerts:
        value_services['alerts'] = BusinessAlertSystem(config)
        logger.info("✅ Alert system initialized")
    
    if enable_tracking:
        value_services['tracker'] = InsightTracker(artifact_path / "insights_database.json")
        logger.info("✅ Insight tracker initialized")
    
    if enable_nlg:
        value_services['nlg'] = NaturalLanguageGenerator({
            'company': business_context.get('company', 'Organization') if business_context else 'Organization',
            'industry': industry_template or 'general'
        })
        logger.info("✅ Natural language generator initialized")
    
    if enable_roi:
        value_services['roi'] = ROICalculator(config.get('roi', {}))
        logger.info("✅ ROI calculator initialized")
    
    try:
        # Step 1: Load data
        logger.info("📥 Step 1: Loading data...")
        df = load_csv(data_path)
        metadata["steps"]["data_loading"] = {
            "records": len(df),
            "features": len(df.columns),
            "status": "completed"
        }
        logger.info(f"  Loaded {df.shape[0]:,} rows × {df.shape[1]} columns")
        
        # Step 2: Clean data
        logger.info("🧹 Step 2: Cleaning data...")
        df_clean = clean_data(df, config=config)
        metadata["steps"]["data_cleaning"] = {
            "records_after": len(df_clean),
            "records_removed": len(df) - len(df_clean),
            "status": "completed"
        }
        logger.info(f"  After cleaning: {df_clean.shape[0]:,} rows")
        
        # Step 3: Create features
        logger.info("⚙️ Step 3: Creating features...")
        df_features = create_features(df_clean, date_column=date_column, config=config)
        metadata["steps"]["feature_engineering"] = {
            "total_features": len(df_features.columns),
            "new_features": len(df_features.columns) - df_clean.shape[1],
            "status": "completed"
        }
        logger.info(f"  Created {len(df_features.columns) - df_clean.shape[1]} new features")
        
        # Step 4: Run analysis
        logger.info("📊 Step 4: Running analysis...")
        analysis_results = run_analysis(df_features, target_col=target_column, config=config)
        metadata["key_insights"] = analysis_results.get("key_insights", [])
        metadata["business_insights"] = analysis_results.get("business_insights", [])
        logger.info(f"  Generated {len(analysis_results.get('key_insights', []))} insights")
        
        # Step 5: Run value-added services
        if value_services:
            logger.info("💎 Step 5: Running value-added services...")
            
            # Alert detection
            if 'alerts' in value_services:
                kpi_cols = list(analysis_results.get('kpi_summary', {}).keys())
                alerts = value_services['alerts'].run_all_checks(
                    df_features,
                    kpi_columns=kpi_cols,
                    thresholds=config.get('alerts', {}).get('thresholds', {}),
                    segment_columns=[col for col in df_features.columns if df_features[col].dtype == 'object'][:3],
                    metric_columns=kpi_cols[:3]
                )
                metadata["alerts"] = {
                    "total": len(alerts),
                    "critical": len([a for a in alerts if a.get('severity') == 'critical']),
                    "high": len([a for a in alerts if a.get('severity') == 'high'])
                }
                value_services['alerts'].save_alerts(
                    artifact_path / "alerts.json",
                    alerts
                )
                logger.info(f"  Alert system: {len(alerts)} alerts detected")
            
            # Insight tracking
            if 'tracker' in value_services:
                tracker = value_services['tracker']
                created_insights = tracker.add_insights_from_analysis(
                    analysis_results,
                    source="Enhanced Pipeline",
                    default_assignee=business_context.get('department', 'Analytics Team') if business_context else 'Analytics Team'
                )
                metadata["insights_tracked"] = len(created_insights)
                tracker.export_to_csv(artifact_path / "insights.csv")
                logger.info(f"  Insight tracker: {len(created_insights)} insights added")
            
            # Natural language generation
            if 'nlg' in value_services:
                nlg = value_services['nlg']
                exec_summary = nlg.generate_executive_summary(
                    analysis_results,
                    company_name=business_context.get('company') if business_context else None
                )
                with open(artifact_path / "executive_summary.md", 'w') as f:
                    f.write(exec_summary)
                
                # Generate email digest
                subject, email_body = nlg.generate_email_digest(analysis_results, recipient_role="executive")
                with open(artifact_path / "email_digest.txt", 'w') as f:
                    f.write(f"Subject: {subject}\n\n{email_body}")
                logger.info("  NLG: Executive summary and email digest generated")
            
            # ROI tracking
            if 'roi' in value_services:
                roi_calc = value_services['roi']
                project = roi_calc.create_project(
                    project_name=business_context.get('project', 'Data Analysis') if business_context else 'Data Analysis',
                    company=business_context.get('company', 'Organization') if business_context else 'Organization',
                    start_date=datetime.now().strftime('%Y-%m-%d'),
                    analyst_hours=2.0,
                    infrastructure_cost=10.0
                )
                
                num_insights = len(analysis_results.get('business_insights', []))
                if num_insights > 0:
                    roi_calc.add_benefit(
                        project_id=project['id'],
                        benefit_type="decision_improvement",
                        description=f"Improved decision-making from {num_insights} insights",
                        amount=num_insights * 5000,
                        frequency="one-time"
                    )
                
                metadata["roi"] = roi_calc.get_project_summary(project['id'])
                roi_calc.export_to_csv(artifact_path / "roi_tracking.csv")
                logger.info(f"  ROI tracking: Project {project['id']} created")
        
        # Step 6: Generate visualizations
        logger.info("📈 Step 6: Generating visualizations...")
        plot_paths = generate_plots(df_features, artifact_path / "figures", config=config)
        metadata["steps"]["visualization"] = {
            "plots_generated": len(plot_paths),
            "status": "completed"
        }
        logger.info(f"  Created {len(plot_paths)} visualizations")
        
        # Step 7: Generate reports
        logger.info("📄 Step 7: Generating reports...")
        generate_report(
            df_features,
            artifact_path / "reports/final_report.md",
            analysis_results=analysis_results,
            business_context=business_context,
            config=config
        )
        generate_storytelling_report(
            df_features,
            insights_list=metadata["key_insights"] + metadata.get("business_insights", []),
            figures_dir=artifact_path / "figures",
            output_file=artifact_path / "reports/storytelling_report.md",
            analysis_results=analysis_results,
            business_context=business_context,
            config=config
        )
        metadata["steps"]["reporting"] = {"status": "completed"}
        logger.info("  Generated 2 reports")
        
        # Step 8: Save processed data
        logger.info("💾 Step 8: Saving processed data...")
        df_features.to_csv(artifact_path / "data/processed/processed_data.csv", index=False)
        
        # Step 9: Save analysis results
        with open(artifact_path / "analysis_results.json", "w") as f:
            json.dump(analysis_results, f, indent=2, default=str)
        
        # Finalize metadata
        metadata["status"] = "completed"
        metadata["execution"]["completed_at"] = datetime.now().isoformat()
        logger.info("✅ Enhanced pipeline completed successfully!")
        
    except Exception as e:
        metadata["status"] = "failed"
        metadata["error"] = str(e)
        logger.exception(f"❌ Pipeline failed: {e}")
    
    finally:
        # Save metadata
        metadata_file = artifact_path / "metadata.json"
        with open(metadata_file, "w") as f:
            json.dump(metadata, f, indent=4, default=str)
        logger.info(f"Metadata saved at {metadata_file}")
    
    return artifact_path, metadata, value_services


def _load_config(config_path: str, industry_template: Optional[str] = None) -> Dict[str, Any]:
    """Load configuration with optional industry template."""
    config = {}
    
    # Load main config
    config_file = Path(config_path)
    if config_file.exists():
        with open(config_file, 'r') as f:
            config = yaml.safe_load(f) or {}
    
    # Apply industry template if specified
    if industry_template:
        templates_file = Path("configs/industry_templates.yaml")
        if templates_file.exists():
            with open(templates_file, 'r') as f:
                templates = yaml.safe_load(f) or {}
            
            if industry_template in templates:
                template_config = templates[industry_template]
                # Merge template config
                for key, value in template_config.items():
                    if key not in config:
                        config[key] = value
                    elif isinstance(value, dict) and isinstance(config[key], dict):
                        config[key].update(value)
    
    return config
