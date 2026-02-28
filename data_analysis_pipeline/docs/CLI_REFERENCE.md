# 🖥️ CLI Reference

## Overview

The command-line interface (CLI) provides easy access to the data analysis pipeline without writing code.

---

## 📦 Installation

```bash
# After installing the package
pip install data-analysis-pipeline

# Or from source
cd data-analysis-template
pip install -e .
```

---

## 🚀 Basic Usage

### Standard Pipeline

```bash
python run_pipeline.py data.csv
```

### Enhanced Pipeline (All Features)

```bash
python run_pipeline.py data.csv --enhanced
```

### With Industry Template

```bash
python run_pipeline.py sales.csv --enhanced --industry retail
```

---

## 📋 Command Reference

### run_pipeline.py

**Usage:**
```bash
python run_pipeline.py <data_path> [options]
```

**Arguments:**

| Argument | Short | Description | Default |
|----------|-------|-------------|---------|
| `data_path` | | Path to input CSV file | Required |
| `--output` | `-o` | Output directory for artifacts | `artifacts` |
| `--config` | `-c` | Path to configuration YAML | `configs/config.yaml` |
| `--date-column` | `-d` | Name of date column | Auto-detect |
| `--target` | `-t` | Target column for analysis | Auto-detect |
| `--company` | | Company name for reports | `Organization` |
| `--project` | | Project name for reports | `Data Analysis` |
| `--industry` | | Industry template | `None` |
| `--enhanced` | | Use enhanced pipeline | `False` |
| `--quiet` | `-q` | Suppress detailed output | `False` |
| `--version` | `-v` | Show version | |
| `--help` | `-h` | Show help message | |

---

## 📝 Examples

### Basic Analysis

```bash
# Analyze a CSV file
python run_pipeline.py sales_data.csv

# Specify output directory
python run_pipeline.py data.csv --output ./results
```

### Enhanced Analysis

```bash
# Run with all business features
python run_pipeline.py sales.csv --enhanced

# With industry template
python run_pipeline.py sales.csv --enhanced --industry retail

# With custom company/project
python run_pipeline.py data.csv --enhanced \
    --company "Acme Corp" \
    --project "Q1 2024 Analysis"
```

### Date and Target Columns

```bash
# Specify date column for time analysis
python run_pipeline.py orders.csv --date-column order_date

# Specify target metric
python run_pipeline.py sales.csv --target revenue

# Both
python run_pipeline.py data.csv \
    --date-column transaction_date \
    --target sales_amount
```

### Industry-Specific Analysis

```bash
# Retail analysis
python run_pipeline.py sales.csv --enhanced --industry retail

# SaaS analysis
python run_pipeline.py metrics.csv --enhanced --industry saas

# Healthcare analysis
python run_pipeline.py patients.csv --enhanced --industry healthcare

# Finance analysis
python run_pipeline.py transactions.csv --enhanced --industry finance

# Manufacturing analysis
python run_pipeline.py production.csv --enhanced --industry manufacturing

# Marketing analysis
python run_pipeline.py campaigns.csv --enhanced --industry marketing

# HR analysis
python run_pipeline.py employees.csv --enhanced --industry hr
```

### Quiet Mode

```bash
# Minimal output (just the result path)
python run_pipeline.py data.csv --quiet
```

---

## 📊 Output

### Standard Output

```
============================================================
🚀 Data Analysis Pipeline
============================================================
📁 Input: /path/to/data.csv
📂 Output: /path/to/artifacts
📅 Date Column: order_date
🎯 Target: revenue
🏢 Context: {'company': 'Acme Corp', 'project': 'Q1 Analysis'}
🔧 Mode: Enhanced
============================================================

📥 Step #1: Loading data...
  Loaded 10,000 rows × 15 columns

🧹 Step #2: Cleaning data...
  After cleaning: 9,950 rows

⚙️ Step #3: Creating features...
  Created 8 new features

📊 Step #4: Running analysis...
  Generated 12 insights

📈 Step #5: Generating visualizations...
  Created 13 visualizations

📄 Step #6: Generating reports...
  Generated 2 reports

💾 Step #7: Saving processed data...

============================================================
✅ Pipeline Completed Successfully!
============================================================

📁 Output Directory: artifacts/artifact_2024-02-28_14h-30m
📊 Status: completed
📝 Insights Generated: 12
💼 Business Insights: 8
🚨 Alerts Detected: 3
📋 Insights Tracked: 12
💰 ROI Tracked: $450,000

📂 Generated Files:
   reports/final_report.md (5,234 bytes)
   reports/storytelling_report.md (3,456 bytes)
   alerts.json (1,234 bytes)
   insights.csv (2,345 bytes)
   roi_tracking.csv (567 bytes)
   figures/correlation_heatmap.png (45,678 bytes)
   ...

============================================================
📖 Next Steps:
   1. Review reports in the output directory
   2. Open final_report.md for detailed analysis
   3. Open storytelling_report.md for executive summary
   4. Check figures/ for visualizations
   5. Check alerts.json for any critical issues
   6. Review insights.csv for action items
   7. Check roi_tracking.csv for value tracking
============================================================
```

### Quiet Output

```
✅ Pipeline completed: artifacts/artifact_2024-02-28_14h-30m
```

---

## 📁 Output Structure

```
artifacts/artifact_TIMESTAMP/
├── reports/
│   ├── final_report.md          # Technical analysis
│   └── storytelling_report.md   # Executive summary
├── figures/                      # Visualizations
│   ├── correlation_heatmap.png
│   ├── dist_*.png
│   └── box_*.png
├── alerts.json                   # Detected alerts (enhanced)
├── insights.csv                  # Tracked insights (enhanced)
├── roi_tracking.csv              # ROI calculations (enhanced)
├── analysis_results.json         # Full analysis data
└── metadata.json                 # Pipeline metadata
```

---

## 🔧 Exit Codes

| Code | Description |
|------|-------------|
| 0 | Success |
| 1 | General error |
| 2 | File not found |
| 3 | Configuration error |
| 4 | Pipeline execution failed |

---

## 💡 Tips

### 1. Use Enhanced Mode for Business Value

```bash
# Always use --enhanced for production analysis
python run_pipeline.py data.csv --enhanced
```

### 2. Specify Industry for Better Results

```bash
# Industry templates provide relevant KPIs and benchmarks
python run_pipeline.py sales.csv --enhanced --industry retail
```

### 3. Use Date Column for Time Analysis

```bash
# Enables trend analysis and time-based features
python run_pipeline.py orders.csv --date-column order_date
```

### 4. Automate with Scripts

```bash
#!/bin/bash
# run_daily_analysis.sh

DATE=$(date +%Y-%m-%d)
python run_pipeline.py \
    data/daily_sales_${DATE}.csv \
    --enhanced \
    --industry retail \
    --company "Acme Corp" \
    --project "Daily Sales Analysis" \
    --output "artifacts/daily/${DATE}"
```

### 5. Chain with Other Tools

```bash
# Run analysis and send notification
python run_pipeline.py data.csv --enhanced && \
    echo "Analysis complete!" | mail -s "BI Report" team@company.com
```

---

## 🐛 Troubleshooting

### File Not Found

```
❌ Error: File not found: /path/to/data.csv
```

**Solution:** Check the file path is correct and file exists.

### Module Not Found

```
❌ Error: Could not import pipeline module
```

**Solution:** Install the package:
```bash
pip install -e .
```

### Configuration Error

```
❌ Pipeline failed: Invalid configuration
```

**Solution:** Check `config.yaml` syntax:
```bash
python -c "import yaml; yaml.safe_load(open('configs/config.yaml'))"
```

---

## 📞 Support

- **Documentation**: [docs/INDEX.md](INDEX.md)
- **Issues**: https://github.com/Abdalrhman10x/data-analysis-template/issues

---

**Analyze data from the command line!** 🖥️
