"""
Author: Abdalrhman Morida
Email: abdalrhman30x@gmail.com
GitHub: https://github.com/Abdalrhman10x
------
Business Alert System - Real-time anomaly detection and notifications
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from datetime import datetime
from pathlib import Path
import json


class BusinessAlertSystem:
    """
    Automated alert system for business-critical metrics.
    Detects anomalies and sends notifications to stakeholders.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize alert system.
        
        Args:
            config: Alert configuration dictionary
        """
        self.config = config or {}
        self.alerts_config = self.config.get('alerts', {})
        self.alerts_history = []
        
    def detect_anomalies(
        self,
        df: pd.DataFrame,
        kpi_columns: List[str],
        method: str = 'zscore',
        threshold: float = 2.0
    ) -> List[Dict[str, Any]]:
        """
        Detect anomalies in KPI columns.
        
        Args:
            df: DataFrame with data
            kpi_columns: List of KPI column names to monitor
            method: Detection method ('zscore', 'iqr', 'mad')
            threshold: Anomaly threshold
            
        Returns:
            List of anomaly alerts
        """
        anomalies = []
        
        for col in kpi_columns:
            if col not in df.columns:
                continue
                
            data = df[col].dropna()
            if len(data) < 10:
                continue
            
            if method == 'zscore':
                mean = data.mean()
                std = data.std()
                z_scores = np.abs((data - mean) / std)
                anomaly_mask = z_scores > threshold
                threshold_val = f">{threshold} std dev"
                
            elif method == 'iqr':
                Q1 = data.quantile(0.25)
                Q3 = data.quantile(0.75)
                IQR = Q3 - Q1
                lower = Q1 - 1.5 * IQR
                upper = Q3 + 1.5 * IQR
                anomaly_mask = (data < lower) | (data > upper)
                threshold_val = f"outside [{lower:.2f}, {upper:.2f}]"
                
            elif method == 'mad':
                median = data.median()
                mad = np.median(np.abs(data - median))
                modified_z = 0.6745 * (data - median) / mad
                anomaly_mask = np.abs(modified_z) > threshold
                threshold_val = f"MAD > {threshold}"
            else:
                continue
            
            anomaly_indices = data[anomaly_mask].index.tolist()
            
            for idx in anomaly_indices:
                anomalies.append({
                    'type': 'anomaly',
                    'severity': 'high' if abs(data[idx] - data.mean()) > 3 * data.std() else 'medium',
                    'metric': col,
                    'value': data[idx],
                    'expected_range': threshold_val,
                    'timestamp': str(idx) if isinstance(idx, (int, str)) else str(idx),
                    'detected_at': datetime.now().isoformat(),
                    'message': f"🚨 Anomaly detected: {col} = {data[idx]:,.2f} ({threshold_val})"
                })
        
        return anomalies
    
    def detect_threshold_breaches(
        self,
        df: pd.DataFrame,
        thresholds: Dict[str, Dict[str, float]]
    ) -> List[Dict[str, Any]]:
        """
        Detect when metrics breach configured thresholds.
        
        Args:
            df: DataFrame with data
            thresholds: Dict like {'revenue': {'min': 10000, 'max': 100000}}
            
        Returns:
            List of threshold breach alerts
        """
        breaches = []
        
        for metric, limits in thresholds.items():
            if metric not in df.columns:
                continue
            
            current = df[metric].iloc[-1] if len(df) > 0 else 0
            
            if 'min' in limits and current < limits['min']:
                breaches.append({
                    'type': 'threshold_breach',
                    'severity': 'critical',
                    'metric': metric,
                    'value': current,
                    'threshold': limits['min'],
                    'breach_type': 'below_minimum',
                    'detected_at': datetime.now().isoformat(),
                    'message': f"🔴 {metric} ({current:,.2f}) below minimum ({limits['min']:,.2f})"
                })
            
            if 'max' in limits and current > limits['max']:
                breaches.append({
                    'type': 'threshold_breach',
                    'severity': 'critical',
                    'metric': metric,
                    'value': current,
                    'threshold': limits['max'],
                    'breach_type': 'above_maximum',
                    'detected_at': datetime.now().isoformat(),
                    'message': f"🔴 {metric} ({current:,.2f}) above maximum ({limits['max']:,.2f})"
                })
        
        return breaches
    
    def detect_pct_changes(
        self,
        df: pd.DataFrame,
        kpi_columns: List[str],
        pct_threshold: float = 15.0
    ) -> List[Dict[str, Any]]:
        """
        Detect significant percentage changes in KPIs.
        
        Args:
            df: DataFrame with time-series data
            kpi_columns: KPI columns to monitor
            pct_threshold: Percentage change threshold for alerts
            
        Returns:
            List of change alerts
        """
        changes = []
        
        for col in kpi_columns:
            if col not in df.columns or len(df) < 2:
                continue
            
            # Calculate period-over-period change
            current = df[col].iloc[-1]
            previous = df[col].iloc[-2]
            
            if previous == 0:
                continue
                
            pct_change = ((current - previous) / abs(previous)) * 100
            
            if abs(pct_change) >= pct_threshold:
                changes.append({
                    'type': 'percent_change',
                    'severity': 'high' if abs(pct_change) > 25 else 'medium',
                    'metric': col,
                    'current_value': current,
                    'previous_value': previous,
                    'percent_change': round(pct_change, 2),
                    'direction': 'increase' if pct_change > 0 else 'decrease',
                    'detected_at': datetime.now().isoformat(),
                    'message': f"{'📈' if pct_change > 0 else '📉'} {col} {pct_change:+.1f}% ({previous:,.2f} → {current:,.2f})"
                })
        
        return changes
    
    def detect_segment_outliers(
        self,
        df: pd.DataFrame,
        segment_column: str,
        metric_column: str,
        method: str = 'zscore'
    ) -> List[Dict[str, Any]]:
        """
        Detect segments that are statistical outliers.
        
        Args:
            df: DataFrame with segment data
            segment_column: Column with segment names
            metric_column: Metric to compare across segments
            method: Detection method
            
        Returns:
            List of segment outlier alerts
        """
        outliers = []
        
        if segment_column not in df.columns or metric_column not in df.columns:
            return outliers
        
        # Aggregate by segment
        segment_stats = df.groupby(segment_column)[metric_column].agg(['mean', 'std', 'count']).reset_index()
        
        overall_mean = segment_stats['mean'].mean()
        overall_std = segment_stats['mean'].std()
        
        if overall_std == 0:
            return outliers
        
        for _, row in segment_stats.iterrows():
            z_score = (row['mean'] - overall_mean) / overall_std
            
            if abs(z_score) > 2:
                outliers.append({
                    'type': 'segment_outlier',
                    'severity': 'high' if abs(z_score) > 3 else 'medium',
                    'segment': f"{segment_column}={row[segment_column]}",
                    'metric': metric_column,
                    'segment_value': row['mean'],
                    'overall_average': overall_mean,
                    'z_score': round(z_score, 2),
                    'direction': 'above_average' if z_score > 0 else 'below_average',
                    'detected_at': datetime.now().isoformat(),
                    'message': f"{'⭐' if z_score > 0 else '⚠️'} {row[segment_column]} {metric_column} ({row['mean']:,.2f}) is {'above' if z_score > 0 else 'below'} average ({overall_mean:,.2f})"
                })
        
        return outliers
    
    def run_all_checks(
        self,
        df: pd.DataFrame,
        kpi_columns: List[str],
        thresholds: Optional[Dict[str, Dict[str, float]]] = None,
        segment_columns: Optional[List[str]] = None,
        metric_columns: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        Run all alert checks and return consolidated alerts.
        
        Args:
            df: DataFrame with data
            kpi_columns: KPI columns to monitor
            thresholds: Optional threshold configuration
            segment_columns: Optional segment columns for outlier detection
            metric_columns: Optional metric columns for segment analysis
            
        Returns:
            Consolidated list of all alerts
        """
        all_alerts = []
        
        # Anomaly detection
        anomalies = self.detect_anomalies(df, kpi_columns)
        all_alerts.extend(anomalies)
        
        # Threshold breaches
        if thresholds:
            breaches = self.detect_threshold_breaches(df, thresholds)
            all_alerts.extend(breaches)
        
        # Percentage changes
        pct_changes = self.detect_pct_changes(df, kpi_columns)
        all_alerts.extend(pct_changes)
        
        # Segment outliers
        if segment_columns and metric_columns:
            for seg_col in segment_columns[:3]:
                for met_col in metric_columns[:3]:
                    outliers = self.detect_segment_outliers(df, seg_col, met_col)
                    all_alerts.extend(outliers)
        
        # Sort by severity
        severity_order = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}
        all_alerts.sort(key=lambda x: severity_order.get(x.get('severity', 'low'), 4))
        
        # Store in history
        self.alerts_history.extend(all_alerts)
        
        return all_alerts
    
    def format_alerts_for_email(self, alerts: List[Dict[str, Any]], company_name: str = "Company") -> str:
        """
        Format alerts for email notification.
        
        Args:
            alerts: List of alert dictionaries
            company_name: Company name for email header
            
        Returns:
            Formatted email body
        """
        if not alerts:
            return "✅ No alerts detected in the latest analysis."
        
        email = f"""
<html>
<head>
<style>
    body {{ font-family: Arial, sans-serif; }}
    .critical {{ color: #DC3545; }}
    .high {{ color: #FF8C00; }}
    .medium {{ color: #FFC107; }}
    table {{ border-collapse: collapse; width: 100%; }}
    th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
    th {{ background-color: #f2f2f2; }}
</style>
</head>
<body>
<h2>🚨 Business Alert Notification</h2>
<p><strong>Company:</strong> {company_name}</p>
<p><strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
<p><strong>Total Alerts:</strong> {len(alerts)}</p>

<h3>Alert Summary</h3>
<table>
<tr><th>Severity</th><th>Metric</th><th>Message</th><th>Time</th></tr>
"""
        
        for alert in alerts[:20]:  # Limit to 20 alerts
            severity_class = alert.get('severity', 'medium')
            email += f"""
<tr class="{severity_class}">
    <td>{alert.get('severity', 'N/A').upper()}</td>
    <td>{alert.get('metric', 'N/A')}</td>
    <td>{alert.get('message', 'N/A')}</td>
    <td>{alert.get('detected_at', 'N/A')[:16]}</td>
</tr>
"""
        
        email += """
</table>

<h3>Recommended Actions</h3>
<ol>
    <li>Review critical and high severity alerts immediately</li>
    <li>Investigate root causes</li>
    <li>Take corrective actions</li>
    <li>Document findings and resolutions</li>
</ol>

<p><em>This is an automated alert from the Business Intelligence System.</em></p>
</body>
</html>
"""
        
        return email
    
    def save_alerts(self, output_path: Path, alerts: List[Dict[str, Any]]):
        """
        Save alerts to JSON file.
        
        Args:
            output_path: Path to save alerts
            alerts: List of alerts
        """
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump({
                'generated_at': datetime.now().isoformat(),
                'total_alerts': len(alerts),
                'alerts': alerts,
                'history_count': len(self.alerts_history)
            }, f, indent=2, default=str)
    
    def get_alert_summary(self) -> Dict[str, Any]:
        """
        Get summary statistics of alerts history.
        
        Returns:
            Dictionary with alert summary
        """
        if not self.alerts_history:
            return {'total': 0}
        
        by_type = {}
        by_severity = {}
        by_metric = {}
        
        for alert in self.alerts_history:
            alert_type = alert.get('type', 'unknown')
            severity = alert.get('severity', 'unknown')
            metric = alert.get('metric', 'unknown')
            
            by_type[alert_type] = by_type.get(alert_type, 0) + 1
            by_severity[severity] = by_severity.get(severity, 0) + 1
            by_metric[metric] = by_metric.get(metric, 0) + 1
        
        return {
            'total': len(self.alerts_history),
            'by_type': by_type,
            'by_severity': by_severity,
            'by_metric': by_metric,
            'most_recent': self.alerts_history[-1].get('detected_at') if self.alerts_history else None
        }
