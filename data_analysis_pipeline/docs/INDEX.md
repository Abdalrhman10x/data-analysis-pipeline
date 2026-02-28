# 📚 Documentation Index

Welcome to the **Data Analysis Pipeline** documentation. This guide provides comprehensive information for using, configuring, and extending the pipeline.

---

## 📖 Documentation Structure

| Document | Location | Description |
|----------|----------|-------------|
| **[README](../README.md)** | Root | Main project documentation and quick start |
| **[Business Value Features](BUSINESS_VALUE_FEATURES.md)** | docs/ | Guide to value-maximizing features |
| **[Configuration Guide](CONFIGURATION.md)** | docs/ | Complete configuration reference |
| **[Notebooks Guide](../data_analysis_pipeline/notebooks/README.md)** | notebooks/ | Jupyter notebook documentation |
| **[CLI Reference](CLI_REFERENCE.md)** | docs/ | Command-line interface guide |
| **[API Reference](API_REFERENCE.md)** | docs/ | Python API documentation |
| **[Deployment Guide](DEPLOYMENT.md)** | docs/ | Production deployment instructions |

---

## 🚀 Quick Start

### Installation

```bash
# From PyPI (after publishing)
pip install data-analysis-pipeline

# From source
git clone https://github.com/Abdalrhman10x/data-analysis-template.git
cd data-analysis-template
pip install -e .
```

### Basic Usage

```python
from data_analysis_pipeline import run_client_pipeline

artifact_path, metadata = run_client_pipeline(
    data_path="your_data.csv"
)
```

### Enhanced Pipeline

```python
from data_analysis_pipeline import run_enhanced_pipeline

artifact_path, metadata, value_services = run_enhanced_pipeline(
    data_path="your_data.csv",
    industry_template="retail",
    enable_alerts=True,
    enable_tracking=True,
    enable_nlg=True,
    enable_roi=True
)
```

---

## 📁 Documentation by Audience

### For Business Users
- [README](../README.md) - Overview and business value
- [Business Value Features](BUSINESS_VALUE_FEATURES.md) - ROI and business outcomes
- [CLI Reference](CLI_REFERENCE.md) - Running analysis without code

### For Analysts
- [Notebooks Guide](../data_analysis_pipeline/notebooks/README.md) - Interactive analysis
- [Configuration Guide](CONFIGURATION.md) - Customizing analysis
- [API Reference](API_REFERENCE.md) - Python API details

### For Developers
- [API Reference](API_REFERENCE.md) - Complete API documentation
- [Deployment Guide](DEPLOYMENT.md) - Production deployment
- [Configuration Guide](CONFIGURATION.md) - Technical configuration

### For DevOps
- [Deployment Guide](DEPLOYMENT.md) - Production deployment
- [CLI Reference](CLI_REFERENCE.md) - Automation scripts
- [Configuration Guide](CONFIGURATION.md) - Environment configuration

---

## 📊 Feature Documentation

### Core Pipeline
- Data loading and validation
- Data cleaning
- Feature engineering
- Statistical analysis
- Visualization
- Report generation

### Business Value Features
- [Industry Templates](BUSINESS_VALUE_FEATURES.md#industry-templates)
- [Alert System](BUSINESS_VALUE_FEATURES.md#-business-alert-system)
- [Insight Tracking](BUSINESS_VALUE_FEATURES.md#-insight-to-action-tracker)
- [Natural Language](BUSINESS_VALUE_FEATURES.md#-natural-language-generation)
- [ROI Calculator](BUSINESS_VALUE_FEATURES.md#-roi-calculator)

---

## 🔧 Configuration

All pipeline behavior is controlled by `configs/config.yaml`:

```yaml
data_preprocessing:
  drop_duplicates: true
  fill_numeric: "median"
  fill_categorical: "mode"

feature_engineering:
  create_date_features: true
  create_log_transforms: true

analysis:
  correlation_threshold: 0.7

visualization:
  dpi: 150
  max_plots: 15
```

See [Configuration Guide](CONFIGURATION.md) for complete reference.

---

## 📝 Examples

### CLI Examples

```bash
# Standard analysis
python run_pipeline.py sales.csv

# Enhanced analysis with industry template
python run_pipeline.py sales.csv --enhanced --industry retail

# With custom configuration
python run_pipeline.py data.csv \
    --date-column order_date \
    --target revenue \
    --company "Acme Corp" \
    --project "Q1 Analysis"
```

### Python API Examples

```python
# Basic usage
from data_analysis_pipeline import run_client_pipeline
artifact_path, metadata = run_client_pipeline("data.csv")

# Enhanced with all features
from data_analysis_pipeline import run_enhanced_pipeline
artifact_path, metadata, services = run_enhanced_pipeline(
    "data.csv",
    industry_template="retail"
)

# Individual services
from data_analysis_pipeline import BusinessAlertSystem
alerts = BusinessAlertSystem(config)
```

See [API Reference](API_REFERENCE.md) for complete examples.

---

## 🧪 Testing

```bash
# Run all tests
pytest data_analysis_pipeline/tests/ -v

# Run with coverage
pytest --cov=data_analysis_pipeline --cov-report=html

# Run specific test category
pytest -m "unit"
pytest -m "integration"
```

---

## 📞 Support

- **Issues**: https://github.com/Abdalrhman10x/data-analysis-template/issues
- **Discussions**: https://github.com/Abdalrhman10x/data-analysis-template/discussions
- **Email**: abdalrhman30x@gmail.com

---

## 📄 License

MIT License - see [LICENSE](../LICENSE) for details.

---

**Ready to analyze your data?** Start with the [README](../README.md) quick start! 🚀
