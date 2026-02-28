# 🐍 API Reference

## Overview

Complete Python API documentation for the Data Analysis Pipeline.

---

## 📦 Installation

```bash
pip install data-analysis-pipeline
```

---

## 🚀 Quick Start

```python
from data_analysis_pipeline import run_client_pipeline

# Run basic pipeline
artifact_path, metadata = run_client_pipeline(
    data_path="your_data.csv"
)

print(f"Results: {artifact_path}")
```

---

## 📋 Main APIs

### run_client_pipeline

Run the standard data analysis pipeline.

**Signature:**
```python
def run_client_pipeline(
    data_path: str,
    artifacts_root: str = "artifacts",
    config_path: str = "configs/config.yaml",
    date_column: Optional[str] = None
) -> Tuple[Path, Dict[str, Any]]
```

**Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `data_path` | str | Required | Path to input CSV file |
| `artifacts_root` | str | `"artifacts"` | Output directory |
| `config_path` | str | `"configs/config.yaml"` | Configuration file |
| `date_column` | Optional[str] | `None` | Date column name |

**Returns:**
- `artifact_path`: Path to output directory
- `metadata`: Dictionary with pipeline metadata

**Example:**
```python
from data_analysis_pipeline import run_client_pipeline

artifact_path, metadata = run_client_pipeline(
    data_path="sales_data.csv",
    date_column="order_date"
)

print(f"Status: {metadata['status']}")
print(f"Output: {artifact_path}")
```

---

### run_enhanced_pipeline

Run the enhanced pipeline with all business value features.

**Signature:**
```python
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
) -> Tuple[Path, Dict[str, Any], Dict[str, Any]]
```

**Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `data_path` | str | Required | Path to input CSV |
| `artifacts_root` | str | `"artifacts"` | Output directory |
| `config_path` | str | `"configs/config.yaml"` | Configuration file |
| `date_column` | Optional[str] | `None` | Date column name |
| `target_column` | Optional[str] | `None` | Target metric |
| `business_context` | Optional[Dict] | `None` | Company/project info |
| `enable_alerts` | bool | `True` | Enable alert system |
| `enable_tracking` | bool | `True` | Enable insight tracking |
| `enable_nlg` | bool | `True` | Enable NLG |
| `enable_roi` | bool | `True` | Enable ROI calculator |
| `industry_template` | Optional[str] | `None` | Industry template name |

**Returns:**
- `artifact_path`: Path to output directory
- `metadata`: Pipeline metadata dictionary
- `value_services`: Dictionary of initialized services

**Example:**
```python
from data_analysis_pipeline import run_enhanced_pipeline

artifact_path, metadata, services = run_enhanced_pipeline(
    data_path="sales_data.csv",
    industry_template="retail",
    business_context={
        "company": "Acme Corp",
        "project": "Q1 Analysis"
    }
)

# Access services
alerts = services['alerts']
tracker = services['tracker']
roi = services['roi']
```

---

## 🔔 BusinessAlertSystem

Detect anomalies and send alerts.

**Signature:**
```python
class BusinessAlertSystem:
    def __init__(self, config: Optional[Dict[str, Any]] = None)
    def detect_anomalies(df, kpi_columns, method='zscore', threshold=2.0) -> List[Dict]
    def detect_threshold_breaches(df, thresholds) -> List[Dict]
    def detect_pct_changes(df, kpi_columns, pct_threshold=15.0) -> List[Dict]
    def detect_segment_outliers(df, segment_col, metric_col) -> List[Dict]
    def run_all_checks(df, kpi_columns, thresholds, segment_columns, metric_columns) -> List[Dict]
    def save_alerts(output_path, alerts)
    def get_alert_summary() -> Dict[str, Any]
    def format_alerts_for_email(alerts, company_name) -> str
```

**Example:**
```python
from data_analysis_pipeline import BusinessAlertSystem

alerts = BusinessAlertSystem(config)

# Run all checks
alert_list = alerts.run_all_checks(
    df=dataframe,
    kpi_columns=['revenue', 'sales'],
    thresholds={'revenue': {'min': 100000}}
)

# Get summary
summary = alerts.get_alert_summary()
print(f"Total alerts: {summary['total']}")
```

---

## 📋 InsightTracker

Track insights from discovery to action.

**Signature:**
```python
class InsightTracker:
    def __init__(self, storage_path: Optional[Path] = None)
    def add_insight(insight_text, source, metric, segment, severity, estimated_impact, assigned_to, due_date) -> Dict
    def update_status(insight_id, status, action_taken, outcome, actual_impact) -> Optional[Dict]
    def add_insights_from_analysis(analysis_results, source, auto_assign, default_assignee) -> List[Dict]
    def get_insights_by_status(status) -> List[Dict]
    def get_insights_by_assignee(assigned_to) -> List[Dict]
    def get_overdue_insights() -> List[Dict]
    def get_summary() -> Dict[str, Any]
    def export_to_csv(output_path) -> Path
    def generate_executive_report() -> str
```

**Example:**
```python
from data_analysis_pipeline import InsightTracker

tracker = InsightTracker(Path("insights.json"))

# Add insights from analysis
tracker.add_insights_from_analysis(
    analysis_results=results,
    source="Q1 Analysis",
    default_assignee="Operations Team"
)

# Update status
tracker.update_status(
    insight_id="INS-0001",
    status="completed",
    action_taken="Implemented program",
    outcome="Sales up 15%",
    actual_impact=150000
)

# Get summary
summary = tracker.get_summary()
print(f"Closure rate: {summary['closure_rate']}%")
```

---

## 📝 NaturalLanguageGenerator

Generate business narratives from data.

**Signature:**
```python
class NaturalLanguageGenerator:
    def __init__(self, config: Optional[Dict[str, Any]] = None)
    def generate_kpi_summary(kpi_summary) -> str
    def generate_correlation_narrative(feature1, feature2, correlation, context) -> str
    def generate_segment_narrative(segment_column, metric, top_performers, bottom_performers, variance_explained) -> str
    def generate_trend_narrative(metric, values, dates) -> str
    def generate_executive_summary(analysis_results, company_name) -> str
    def generate_email_digest(analysis_results, recipient_role) -> Tuple[str, str]
```

**Example:**
```python
from data_analysis_pipeline import NaturalLanguageGenerator

nlg = NaturalLanguageGenerator({
    'company': 'Acme Corp',
    'industry': 'retail'
})

# Generate executive summary
summary = nlg.generate_executive_summary(analysis_results)

# Generate email digest
subject, email = nlg.generate_email_digest(
    analysis_results,
    recipient_role="executive"
)
```

---

## 💰 ROICalculator

Calculate and track ROI.

**Signature:**
```python
class ROICalculator:
    def __init__(self, config: Optional[Dict[str, Any]] = None)
    def create_project(project_name, company, start_date, analyst_hours, infrastructure_cost) -> Dict
    def add_benefit(project_id, benefit_type, description, amount, frequency, realized_date) -> bool
    def update_costs(project_id, analyst_hours, infrastructure_cost, other_costs) -> bool
    def get_project_summary(project_id) -> Optional[Dict]
    def get_portfolio_summary() -> Dict[str, Any]
    def generate_roi_report(project_id) -> str
    def export_to_csv(output_path) -> Path
```

**Example:**
```python
from data_analysis_pipeline import ROICalculator

roi = ROICalculator({'hourly_rate': 150})

# Create project
project = roi.create_project(
    project_name="Q1 Analysis",
    company="Acme Corp",
    start_date="2026-01-01",
    analyst_hours=40
)

# Add benefits
roi.add_benefit(
    project_id=project['id'],
    benefit_type="revenue_increase",
    description="Identified $500K opportunity",
    amount=500000,
    frequency="one-time"
)

# Get summary
summary = roi.get_project_summary(project['id'])
print(f"ROI: {summary['roi_pct']:.0f}%")
```

---

## 📊 Service Modules

### Data Loading

```python
from data_analysis_pipeline.services.data_preprocessing.loader import load_csv, load_excel

df = load_csv("data.csv")
df = load_excel("data.xlsx", sheet_name=0)
```

### Data Cleaning

```python
from data_analysis_pipeline.services.data_cleaning.cleaner import clean_data, remove_outliers

df_clean = clean_data(df, config=config)
df_no_outliers = remove_outliers(df, config=config)
```

### Feature Engineering

```python
from data_analysis_pipeline.services.feature_engineering.features import create_features, create_aggregation_features

df_features = create_features(df, date_column="date", config=config)
df_agg = create_aggregation_features(df, group_by_col="segment", agg_cols=["revenue"])
```

### Analysis

```python
from data_analysis_pipeline.services.analysis.analysis_tools import run_analysis, compare_groups

results = run_analysis(df, target_col="revenue", config=config)
comparison = compare_groups(df, group_col="segment", value_col="revenue")
```

### Visualization

```python
from data_analysis_pipeline.services.visualization.viz import generate_plots

plot_paths = generate_plots(df, output_dir=Path("figures"), config=config)
```

### Reporting

```python
from data_analysis_pipeline.services.reporting.report_generator import generate_report, generate_storytelling_report

generate_report(df, output_path, analysis_results, business_context, config)
generate_storytelling_report(df, insights, figures_dir, output_path, analysis_results, business_context, config)
```

### Utilities

```python
from data_analysis_pipeline.services.utils.logger import setup_logger
from data_analysis_pipeline.services.utils.artifact import create_artifact_folder

logger = setup_logger(Path("pipeline.log"))
artifact_path, metadata = create_artifact_folder(artifacts_root="artifacts")
```

---

## 📝 Complete Example

```python
from pathlib import Path
from data_analysis_pipeline import run_enhanced_pipeline
from data_analysis_pipeline import BusinessAlertSystem, InsightTracker, NaturalLanguageGenerator, ROICalculator

# Run enhanced pipeline
artifact_path, metadata, services = run_enhanced_pipeline(
    data_path="sales_data.csv",
    industry_template="retail",
    business_context={
        "company": "Acme Corp",
        "project": "Q1 2024 Analysis",
        "department": "Sales"
    }
)

# Access alerts
alerts = services['alerts']
alert_summary = alerts.get_alert_summary()
print(f"Alerts detected: {alert_summary['total']}")

# Access tracker
tracker = services['tracker']
tracker_summary = tracker.get_summary()
print(f"Insights tracked: {tracker_summary['total']}")

# Access NLG
nlg = services['nlg']
exec_summary = nlg.generate_executive_summary(
    metadata.get('analysis_results', {}),
    company_name="Acme Corp"
)

# Access ROI
roi = services['roi']
roi_summary = roi.get_portfolio_summary()
print(f"Total ROI: ${roi_summary['total_return']:,.0f}")

print(f"\nResults saved to: {artifact_path}")
```

---

## 📞 Support

- **Documentation**: [docs/INDEX.md](INDEX.md)
- **Issues**: https://github.com/Abdalrhman10x/data-analysis-template/issues

---

**Complete Python API for data analysis!** 🐍
