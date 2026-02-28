# 🚀 Deployment Guide

## Overview

This guide covers deploying the Data Analysis Pipeline to production environments.

---

## 📦 Installation Methods

### From PyPI (Recommended)

```bash
pip install data-analysis-pipeline
```

### From Source

```bash
git clone https://github.com/Abdalrhman10x/data-analysis-template.git
cd data-analysis-template
pip install -e .
```

### Docker

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir data-analysis-pipeline

COPY . .

CMD ["python", "run_pipeline.py", "data/input.csv", "--enhanced"]
```

---

## 🏗️ Production Architecture

### Single Server

```
┌─────────────────────────────────────────┐
│           Application Server             │
│  ┌─────────────────────────────────┐    │
│  │   Data Analysis Pipeline        │    │
│  │   - Core Pipeline               │    │
│  │   - Alert System                │    │
│  │   - Insight Tracker             │    │
│  │   - NLG                         │    │
│  │   - ROI Calculator              │    │
│  └─────────────────────────────────┘    │
│                                          │
│  Data: /var/data/analysis/               │
│  Config: /etc/pipeline/config.yaml       │
│  Logs: /var/log/pipeline/                │
└─────────────────────────────────────────┘
```

### Distributed (Recommended for Scale)

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Load      │────▶│  Pipeline   │────▶│   Output    │
│  Balancer   │     │  Workers    │     │  Storage    │
└─────────────┘     └─────────────┘     └─────────────┘
                           │
                    ┌──────┴──────┐
                    │             │
              ┌─────▼─────┐ ┌────▼─────┐
              │  Alert    │ │  Report  │
              │  Service  │ │  Service │
              └───────────┘ └──────────┘
```

---

## ⚙️ Configuration

### Environment Variables

```bash
# Pipeline configuration
export PIPELINE_CONFIG_PATH=/etc/pipeline/config.yaml
export PIPELINE_ARTIFACTS_ROOT=/var/data/artifacts
export PIPELINE_LOG_LEVEL=INFO

# Business context
export PIPELINE_COMPANY="Acme Corp"
export PIPELINE_PROJECT="Production Analysis"

# Optional features
export PIPELINE_ENABLE_ALERTS=true
export PIPELINE_ENABLE_TRACKING=true
export PIPELINE_ENABLE_NLG=true
export PIPELINE_ENABLE_ROI=true
```

### Production Config

```yaml
# /etc/pipeline/config.yaml

data_preprocessing:
  drop_duplicates: true
  fill_numeric: "median"
  fill_categorical: "mode"
  drop_missing_threshold: 0.5

feature_engineering:
  enabled: true
  create_date_features: true
  create_log_transforms: true

analysis:
  correlation_threshold: 0.7
  generate_insights: true

visualization:
  dpi: 150
  max_figures: 20

logging:
  level: "INFO"
  file_output: true
  console_output: false

alerts:
  zscore_threshold: 2.5
  percent_change_threshold: 20.0
```

---

## 📁 Directory Structure

### Production Layout

```
/opt/pipeline/
├── bin/
│   └── run_pipeline.py          # Entry point
├── lib/
│   └── data_analysis_pipeline/  # Package
├── config/
│   ├── config.yaml              # Main config
│   └── industry_templates.yaml  # Templates
├── data/
│   ├── input/                   # Input data
│   ├── output/                  # Artifacts
│   └── processed/               # Processed data
├── logs/
│   ├── pipeline.log
│   └── alerts.log
└── scripts/
    ├── daily_analysis.sh        # Scheduled jobs
    └── send_reports.sh          # Report distribution
```

---

## 🔄 Automation

### Cron Jobs

```bash
# /etc/cron.d/pipeline

# Daily analysis at 6 AM
0 6 * * * pipeline /opt/pipeline/scripts/daily_analysis.sh >> /var/log/pipeline/cron.log 2>&1

# Weekly executive report on Monday at 8 AM
0 8 * * 1 pipeline /opt/pipeline/scripts/send_reports.sh >> /var/log/pipeline/cron.log 2>&1
```

### Systemd Service

```ini
# /etc/systemd/system/pipeline.service

[Unit]
Description=Data Analysis Pipeline
After=network.target

[Service]
Type=oneshot
User=pipeline
Group=pipeline
WorkingDirectory=/opt/pipeline
ExecStart=/opt/pipeline/bin/run_pipeline.py /opt/pipeline/data/input/latest.csv --enhanced
Environment=PIPELINE_CONFIG_PATH=/opt/pipeline/config/config.yaml
Environment=PIPELINE_ARTIFACTS_ROOT=/opt/pipeline/data/output

[Install]
WantedBy=multi-user.target
```

### Usage

```bash
# Enable service
sudo systemctl enable pipeline

# Run manually
sudo systemctl start pipeline

# Check status
sudo systemctl status pipeline
```

---

## 📊 Monitoring

### Health Checks

```bash
#!/bin/bash
# /opt/pipeline/scripts/health_check.sh

# Check if pipeline ran successfully
if [ -f /opt/pipeline/data/output/latest/metadata.json ]; then
    STATUS=$(jq -r '.status' /opt/pipeline/data/output/latest/metadata.json)
    if [ "$STATUS" = "completed" ]; then
        echo "✅ Pipeline healthy"
        exit 0
    fi
fi

echo "❌ Pipeline unhealthy"
exit 1
```

### Log Aggregation

```yaml
# Filebeat configuration
filebeat.inputs:
- type: log
  enabled: true
  paths:
    - /var/log/pipeline/*.log
  fields:
    service: data-pipeline

output.elasticsearch:
  hosts: ["localhost:9200"]
  index: "pipeline-logs-%{+yyyy.MM.dd}"
```

### Metrics

```python
# Prometheus metrics exporter
from prometheus_client import Counter, Histogram, start_http_server

PIPELINE_RUNS = Counter('pipeline_runs_total', 'Total pipeline runs')
PIPELINE_DURATION = Histogram('pipeline_duration_seconds', 'Pipeline duration')
PIPELINE_ERRORS = Counter('pipeline_errors_total', 'Total pipeline errors')

def run_with_metrics():
    with PIPELINE_DURATION.time():
        PIPELINE_RUNS.inc()
        try:
            run_enhanced_pipeline(...)
        except Exception as e:
            PIPELINE_ERRORS.inc()
            raise
```

---

## 🔒 Security

### File Permissions

```bash
# Create pipeline user
sudo useradd -r -s /bin/false pipeline

# Set permissions
sudo chown -R pipeline:pipeline /opt/pipeline
sudo chmod -R 750 /opt/pipeline

# Secure config
sudo chmod 600 /opt/pipeline/config/config.yaml
```

### Secrets Management

```bash
# Use environment variables for secrets
export DATABASE_PASSWORD=$(aws secretsmanager get-secret-value ...)
export API_KEY=$(vault kv get -field=key secret/pipeline)

# Or use a secrets file (restricted permissions)
sudo chmod 600 /etc/pipeline/secrets.env
```

---

## 📈 Scaling

### Horizontal Scaling

```yaml
# Kubernetes deployment
apiVersion: apps/v1
kind: Deployment
metadata:
  name: pipeline
spec:
  replicas: 3
  selector:
    matchLabels:
      app: pipeline
  template:
    spec:
      containers:
      - name: pipeline
        image: data-analysis-pipeline:latest
        resources:
          requests:
            memory: "2Gi"
            cpu: "1000m"
          limits:
            memory: "4Gi"
            cpu: "2000m"
```

### Load Balancing

```nginx
# nginx configuration
upstream pipeline_workers {
    server worker1:8000;
    server worker2:8000;
    server worker3:8000;
}

server {
    listen 80;
    
    location /api/analyze {
        proxy_pass http://pipeline_workers;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## 🧪 Testing

### Pre-Deployment

```bash
# Run all tests
pytest data_analysis_pipeline/tests/ -v

# Run with coverage
pytest --cov=data_analysis_pipeline --cov-report=html

# Integration tests
pytest -m integration
```

### Post-Deployment

```bash
#!/bin/bash
# /opt/pipeline/scripts/smoke_test.sh

# Test with sample data
python run_pipeline.py /opt/pipeline/data/test/sample.csv --quiet

if [ $? -eq 0 ]; then
    echo "✅ Smoke test passed"
    exit 0
else
    echo "❌ Smoke test failed"
    exit 1
fi
```

---

## 📞 Support

- **Documentation**: [docs/INDEX.md](INDEX.md)
- **Issues**: https://github.com/Abdalrhman10x/data-analysis-template/issues

---

**Deploy with confidence!** 🚀
