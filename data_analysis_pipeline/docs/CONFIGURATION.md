# 🔧 Configuration Guide

## Overview

All pipeline behavior is controlled by YAML configuration files. This guide covers all configuration options.

---

## 📁 Configuration Files

| File | Location | Purpose |
|------|----------|---------|
| `config.yaml` | `configs/` | Main pipeline configuration |
| `industry_templates.yaml` | `configs/` | Industry-specific presets |

---

## 📋 Main Configuration (config.yaml)

### Data Preprocessing

```yaml
data_preprocessing:
  # Remove duplicate rows
  drop_duplicates: true
  
  # How to fill missing numeric values: "mean", "median", "zero"
  fill_numeric: "median"
  
  # How to fill missing categorical values: "mode", "missing"
  fill_categorical: "mode"
  
  # Drop columns with more than this fraction of missing values (0.0-1.0)
  drop_missing_threshold: 0.5
  
  # Outlier removal (optional)
  remove_outliers: false
  outlier_method: "iqr"  # "iqr" or "zscore"
  outlier_multiplier: 1.5
```

### Feature Engineering

```yaml
feature_engineering:
  # Enable/disable feature engineering entirely
  enabled: true
  
  # Create time-based features from date column
  create_date_features: true
  
  # Create log transforms for skewed numeric columns
  create_log_transforms: true
  log_transform_threshold: 1.0  # Skewness threshold
  
  # Create binned features for numeric columns
  create_bins: true
  bin_strategy: "qcut"  # "qcut" (quantile) or "cut" (equal width)
  num_bins: 4
  
  # One-hot encode categorical variables
  one_hot_encode: true
  max_categories_for_encoding: 10  # Only encode if unique values <= this
```

### Analysis

```yaml
analysis:
  # Correlation analysis
  correlation_threshold: 0.7  # Minimum |r| to flag as "high correlation"
  
  # Generate automated insights
  generate_insights: true
  
  # KPI detection keywords
  kpi_keywords:
    - revenue
    - sales
    - profit
    - cost
    - price
    - amount
    - value
    - quantity
    - score
    - rating
    - performance
    - salary
  
  # Columns to exclude from KPI detection
  exclude_from_kpi:
    - id
    - index
    - key
    - code
    - num
  
  # Segment analysis
  segment_analysis:
    enabled: true
    max_categories: 20
    min_variance_explained: 0.1
  
  # Statistical tests
  statistical_tests:
    enabled: true
    significance_level: 0.05
```

### Visualization

```yaml
visualization:
  # Matplotlib/Seaborn style
  style: "whitegrid"  # Options: whitegrid, darkgrid, white, dark
  
  # Figure settings
  figure:
    dpi: 150
    figsize_width: 10
    figsize_height: 6
    bbox_inches: "tight"
  
  # Which plots to generate
  plots:
    distribution: true
    boxplot: true
    countplot: true
    correlation_heatmap: true
    summary_table: true
    time_series: true
  
  # Limits
  max_numeric_plots: 5
  max_categorical_plots: 5
  max_figures: 15
  
  # Colors
  colors:
    primary: "steelblue"
    secondary: "coral"
    heatmap_cmap: "coolwarm"
```

### Reporting

```yaml
reporting:
  # Include sections in reports
  sections:
    executive_summary: true
    data_quality: true
    summary_statistics: true
    segment_analysis: true
    correlations: true
    recommendations: true
    next_steps: true
  
  # Report customization
  customization:
    default_company: "Organization"
    default_project: "Data Analysis"
    include_data_tables: true
    max_category_rows: 10
  
  # Recommendations settings
  recommendations:
    max_recommendations: 5
    include_data_quality_recommendations: true
    include_segment_recommendations: true
    include_correlation_recommendations: true
  
  # Storytelling report settings
  storytelling:
    enabled: true
    include_action_plan: true
    include_visual_evidence: true
    max_insights: 8
    max_figures_in_report: 8
```

### Logging

```yaml
logging:
  # Log level: DEBUG, INFO, WARNING, ERROR, CRITICAL
  level: "INFO"
  
  # Log format
  format: "%(asctime)s [%(levelname)s] %(message)s"
  
  # Log to console
  console_output: true
  
  # Log to file
  file_output: true
  
  # Save pipeline metadata
  save_metadata: true
```

### Alerts

```yaml
alerts:
  # Detection thresholds
  zscore_threshold: 2.0
  iqr_multiplier: 1.5
  percent_change_threshold: 15.0
  
  # Notification settings
  notifications:
    enabled: false
    email: []
    slack_webhook: ""
```

### ROI Tracking

```yaml
roi:
  # Default hourly rate for analyst time
  hourly_rate: 100
  
  # Default benefit multipliers
  benefit_multipliers:
    decision_improvement: 5000
    time_savings: 150
    revenue_increase: 1.0
    cost_reduction: 1.0
```

---

## 🏭 Industry Templates (industry_templates.yaml)

### Retail

```yaml
retail:
  industry: "Retail & E-commerce"
  
  kpi_keywords:
    - revenue
    - sales
    - margin
    - inventory
    - turnover
    - aov
    - conversion
    - cart
    - orders
    - gmv
  
  segment_columns:
    - store
    - region
    - category
    - sku
    - channel
    - customer_segment
  
  benchmarks:
    inventory_turnover: 8.0
    gross_margin_pct: 35.0
    conversion_rate_pct: 3.0
    aov: 100.0
    customer_retention_pct: 60.0
  
  alerts:
    sales_drop_pct: 15.0
    inventory_low_days: 7
    conversion_drop_pct: 20.0
```

### SaaS

```yaml
saas:
  industry: "SaaS & Technology"
  
  kpi_keywords:
    - arr
    - mrr
    - revenue
    - churn
    - retention
    - cac
    - ltv
    - users
    - activation
    - engagement
  
  segment_columns:
    - plan
    - cohort
    - channel
    - region
    - company_size
    - industry
  
  benchmarks:
    churn_rate_pct: 5.0
    ltv_cac_ratio: 3.0
    activation_rate_pct: 60.0
    nps_score: 50
    gross_retention_pct: 90.0
  
  alerts:
    churn_spike_pct: 20.0
    mrr_drop_pct: 10.0
    activation_drop_pct: 15.0
```

### Healthcare

```yaml
healthcare:
  industry: "Healthcare"
  
  kpi_keywords:
    - patients
    - admissions
    - readmission
    - los
    - mortality
    - occupancy
    - wait_time
    - satisfaction
  
  segment_columns:
    - department
    - physician
    - diagnosis
    - payer
    - facility
  
  benchmarks:
    readmission_rate_pct: 15.0
    avg_length_of_stay: 4.5
    mortality_rate_pct: 2.0
    patient_satisfaction: 85.0
    occupancy_rate_pct: 85.0
  
  alerts:
    readmission_spike_pct: 20.0
    los_increase_pct: 15.0
    satisfaction_drop_pct: 10.0
```

### Finance

```yaml
finance:
  industry: "Finance & Banking"
  
  kpi_keywords:
    - assets
    - deposits
    - loans
    - npl
    - nir
    - roi
    - revenue
    - profit
    - aum
  
  segment_columns:
    - branch
    - product
    - customer_segment
    - region
    - channel
  
  benchmarks:
    npa_ratio_pct: 3.0
    cost_income_ratio_pct: 50.0
    roe_pct: 12.0
    roa_pct: 1.0
    capital_adequacy_pct: 12.0
  
  alerts:
    npa_spike_pct: 10.0
    deposit_drop_pct: 5.0
    fraud_alert_count: 10
```

### Manufacturing

```yaml
manufacturing:
  industry: "Manufacturing"
  
  kpi_keywords:
    - production
    - output
    - defect
    - oee
    - throughput
    - downtime
    - yield
    - scrap
  
  segment_columns:
    - line
    - shift
    - product
    - facility
    - operator
  
  benchmarks:
    oee_pct: 85.0
    defect_rate_pct: 1.0
    yield_pct: 98.0
    on_time_delivery_pct: 95.0
    capacity_utilization_pct: 85.0
  
  alerts:
    defect_spike_pct: 50.0
    downtime_hours: 4
    oee_drop_pct: 10.0
```

### Marketing

```yaml
marketing:
  industry: "Marketing & Advertising"
  
  kpi_keywords:
    - impressions
    - clicks
    - ctr
    - cpc
    - cpa
    - roas
    - conversions
    - spend
    - revenue
  
  segment_columns:
    - campaign
    - channel
    - creative
    - audience
    - region
  
  benchmarks:
    ctr_pct: 2.0
    conversion_rate_pct: 5.0
    roas: 4.0
    cpa: 50.0
    cpc: 1.0
  
  alerts:
    roas_drop_pct: 25.0
    cpa_spike_pct: 30.0
    budget_overrun_pct: 10.0
```

### HR

```yaml
hr:
  industry: "HR & Workforce"
  
  kpi_keywords:
    - headcount
    - turnover
    - retention
    - engagement
    - absenteeism
    - time_to_hire
    - performance
  
  segment_columns:
    - department
    - location
    - manager
    - level
    - tenure
  
  benchmarks:
    turnover_rate_pct: 10.0
    engagement_score: 75.0
    time_to_hire_days: 30
    retention_rate_pct: 90.0
    absenteeism_rate_pct: 3.0
  
  alerts:
    turnover_spike_pct: 20.0
    engagement_drop_pct: 10.0
    absenteeism_spike_pct: 50.0
```

---

## 🔧 Using Configuration

### CLI

```bash
# Use default config
python run_pipeline.py data.csv

# Use custom config
python run_pipeline.py data.csv --config custom_config.yaml

# Use industry template
python run_pipeline.py data.csv --industry retail
```

### Python API

```python
from data_analysis_pipeline import run_enhanced_pipeline

# Load custom config
artifact_path, metadata, _ = run_enhanced_pipeline(
    data_path="data.csv",
    config_path="configs/custom_config.yaml",
    industry_template="retail"
)
```

### Programmatic Override

```python
import yaml

# Load and modify config
with open("configs/config.yaml") as f:
    config = yaml.safe_load(f)

# Override settings
config["data_preprocessing"]["fill_numeric"] = "mean"
config["analysis"]["correlation_threshold"] = 0.8

# Pass to pipeline
artifact_path, metadata, _ = run_enhanced_pipeline(
    data_path="data.csv",
    config=config
)
```

---

## 📝 Best Practices

1. **Start with defaults** - Default config works for most cases
2. **Use industry templates** - Faster setup with pre-configured settings
3. **Version control configs** - Track config changes in git
4. **Environment-specific configs** - Different configs for dev/staging/prod
5. **Document customizations** - Comment why you changed defaults

---

## 📞 Support

- **Examples**: See `configs/` directory
- **Issues**: https://github.com/Abdalrhman10x/data-analysis-template/issues

---

**Configure once, run everywhere!** 🔧
