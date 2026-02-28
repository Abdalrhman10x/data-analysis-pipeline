# 📊 Complete Data Analysis Lifecycle Notebooks

## Overview

This directory contains **6 comprehensive notebooks** covering the entire data analysis lifecycle from raw data to executive deliverables.

---

## 📁 Notebook Sequence

| # | Notebook | Purpose | Key Outputs |
|---|----------|---------|-------------|
| 1 | **01_data_loading.ipynb** | Load & assess data | Data profile, quality report |
| 2 | **02_eda.ipynb** | Explore patterns | Distributions, correlations |
| 3 | **03_feature_engineering.ipynb** | Create features | Enriched dataset |
| 4 | **04_statistical_analysis.ipynb** | Statistical tests | Hypothesis results, CI |
| 5 | **05_visualization.ipynb** | Create charts | 10+ visualizations |
| 6 | **06_reporting.ipynb** | Generate deliverables | Reports, data dictionary |

---

## 🚀 Quick Start

### Option 1: Sequential Analysis (Recommended for Learning)

```bash
cd data_analysis_pipeline/notebooks

# Run each notebook in order
jupyter notebook 01_data_loading.ipynb
jupyter notebook 02_eda.ipynb
jupyter notebook 03_feature_engineering.ipynb
jupyter notebook 04_statistical_analysis.ipynb
jupyter notebook 05_visualization.ipynb
jupyter notebook 06_reporting.ipynb
```

### Option 2: Complete Pipeline (Fastest)

```bash
# Run the complete analysis notebook
jupyter notebook complete_analysis.ipynb
# Run all cells - done in one go!
```

---

## 📖 Notebook Details

### 01_data_loading.ipynb

**Purpose:** Load data and perform initial quality assessment

**Covers:**
- CSV/Excel loading
- Data type detection
- Missing value analysis
- Duplicate detection
- Initial statistics
- Data profiling

**Outputs:**
- `data/interim/data_profile.json`
- Quality assessment report

---

### 02_eda.ipynb

**Purpose:** Explore data patterns and relationships

**Covers:**
- Univariate analysis (distributions)
- Bivariate analysis (relationships)
- Correlation analysis
- Segment analysis
- Outlier detection

**Outputs:**
- Distribution charts
- Correlation heatmap
- Segment comparisons
- Key findings summary

---

### 03_feature_engineering.ipynb

**Purpose:** Create derived features for enhanced analysis

**Covers:**
- Date/time features
- Log transforms
- Binning
- One-hot encoding
- Aggregation features

**Outputs:**
- `data/interim/processed_features.csv`
- `data/interim/feature_list.csv`

---

### 04_statistical_analysis.ipynb

**Purpose:** Statistical validation and hypothesis testing

**Covers:**
- T-tests
- ANOVA
- Confidence intervals
- Group comparisons
- Effect sizes

**Outputs:**
- Statistical test results
- Confidence interval tables
- Analysis JSON

---

### 05_visualization.ipynb

**Purpose:** Create comprehensive visual dashboard

**Covers:**
- Distribution charts
- Correlation heatmaps
- Segment comparisons
- Time series (if applicable)

**Outputs:**
- `artifacts/figures/*.png` (10+ charts)
- Visual dashboard

---

### 06_reporting.ipynb

**Purpose:** Generate final deliverables

**Covers:**
- Technical report generation
- Executive storytelling
- Data dictionary
- Methodology documentation

**Outputs:**
- `reports/final_report.md`
- `reports/storytelling_report.md`
- `data_dictionary.csv`
- `methodology.md`

---

## 📂 Output Structure

After running all notebooks:

```
data_analysis_pipeline/
├── data/
│   ├── raw/                    # Original data
│   ├── interim/                # Intermediate files
│   │   ├── data_profile.json
│   │   ├── processed_features.csv
│   │   └── feature_list.csv
│   └── processed/              # Final processed data
├── artifacts/
│   └── artifact_TIMESTAMP/
│       ├── data/processed/
│       │   └── processed_data.csv
│       ├── figures/            # 10+ PNG charts
│       ├── reports/
│       │   ├── final_report.md
│       │   └── storytelling_report.md
│       ├── analysis_results.json
│       ├── data_dictionary.csv
│       ├── methodology.md
│       └── metadata.json
└── notebooks/
    ├── complete_analysis.ipynb  # All-in-one
    ├── 01_data_loading.ipynb
    ├── 02_eda.ipynb
    ├── 03_feature_engineering.ipynb
    ├── 04_statistical_analysis.ipynb
    ├── 05_visualization.ipynb
    └── 06_reporting.ipynb
```

---

## 💡 Usage Tips

### For New Projects
1. Start with `complete_analysis.ipynb` for quick results
2. Use individual notebooks for deep dives

### For Learning
1. Run notebooks sequentially (01 → 06)
2. Study each phase's methodology
3. Modify parameters to see effects

### For Production
1. Use `complete_analysis.ipynb` or `run_pipeline.py`
2. Customize `configs/config.yaml`
3. Review generated reports before distribution

---

## 🔧 Configuration

All notebooks use settings from `../configs/config.yaml`:

```yaml
data_preprocessing:
  fill_numeric: "median"
  drop_missing_threshold: 0.5

feature_engineering:
  create_date_features: true
  one_hot_encode: true

analysis:
  correlation_threshold: 0.7

visualization:
  dpi: 150
```

---

## 📞 Support

- **Setup issues:** See `RUNNING_THIS_NOTEBOOK.md`
- **Configuration:** See `../configs/config.yaml`
- **Project overview:** See `../README.md`

---

**Ready to analyze?** Start with `complete_analysis.ipynb` or run notebooks sequentially! 🚀
