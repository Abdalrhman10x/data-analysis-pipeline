"""
Author: Abdalrhman Morida
Email: abdalrhman30x@gmail.com
GitHub: https://github.com/Abdalrhman10x
------
Natural Language Insights Generator - Turn statistics into business narratives
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from datetime import datetime


class NaturalLanguageGenerator:
    """
    Convert statistical findings into clear, actionable business narratives.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize NLG system.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.company_name = self.config.get('company', 'the company')
        self.industry = self.config.get('industry', 'business')
    
    def generate_kpi_summary(self, kpi_summary: Dict[str, Dict[str, float]]) -> str:
        """
        Generate natural language summary of KPIs.
        
        Args:
            kpi_summary: Dictionary of KPI statistics
            
        Returns:
            Natural language summary
        """
        if not kpi_summary:
            return "No key performance indicators were identified in the data."
        
        summary_parts = []
        
        for kpi, stats in list(kpi_summary.items())[:5]:
            kpi_name = kpi.replace('_', ' ').title()
            total = stats.get('total', 0)
            avg = stats.get('mean', 0)
            median = stats.get('median', 0)
            
            if total > 1000000:
                total_str = f"${total/1000000:.1f}M"
            elif total > 1000:
                total_str = f"{total/1000:.1f}K"
            else:
                total_str = f"{total:,.0f}"
            
            summary_parts.append(f"{kpi_name} totaled {total_str}, with an average of {avg:,.1f} per record.")
        
        return " ".join(summary_parts)
    
    def generate_correlation_narrative(
        self,
        feature1: str,
        feature2: str,
        correlation: float,
        context: Optional[str] = None
    ) -> str:
        """
        Generate narrative explaining a correlation.
        
        Args:
            feature1: First variable name
            feature2: Second variable name
            correlation: Correlation coefficient
            context: Optional business context
            
        Returns:
            Natural language explanation
        """
        strength = self._get_correlation_strength(abs(correlation))
        direction = "positive" if correlation > 0 else "negative"
        
        if correlation > 0:
            action_phrase = f"increases in {feature1.replace('_', ' ')} tend to accompany increases in {feature2.replace('_', ' ')}"
        else:
            action_phrase = f"increases in {feature1.replace('_', ' ')} tend to accompany decreases in {feature2.replace('_', ' ')}"
        
        narrative = f"There is a {strength} {direction} correlation (r={correlation:.2f}) between {feature1.replace('_', ' ')} and {feature2.replace('_', ' ')}. This means that {action_phrase}."
        
        if context:
            narrative += f" {context}"
        
        # Add business implication
        if abs(correlation) >= 0.7:
            if correlation > 0:
                narrative += f" From a business perspective, investing in {feature1.replace('_', ' ')} may help drive improvements in {feature2.replace('_', ' ')}."
            else:
                narrative += f" This trade-off relationship suggests that optimizing one metric may require accepting changes in the other."
        
        return narrative
    
    def _get_correlation_strength(self, abs_corr: float) -> str:
        """Get textual description of correlation strength."""
        if abs_corr >= 0.9:
            return "very strong"
        elif abs_corr >= 0.7:
            return "strong"
        elif abs_corr >= 0.5:
            return "moderate"
        elif abs_corr >= 0.3:
            return "weak"
        else:
            return "negligible"
    
    def generate_segment_narrative(
        self,
        segment_column: str,
        metric: str,
        top_performers: List[str],
        bottom_performers: List[str],
        variance_explained: float
    ) -> str:
        """
        Generate narrative about segment performance.
        
        Args:
            segment_column: Name of segment column
            metric: Metric being analyzed
            top_performers: List of top performing segments
            bottom_performers: List of bottom performing segments
            variance_explained: Variance explained by segmentation
            
        Returns:
            Natural language explanation
        """
        segment_name = segment_column.replace('_', ' ').title()
        metric_name = metric.replace('_', ' ').title()
        
        narrative = f"{segment_name} has a significant impact on {metric_name}, explaining {variance_explained*100:.0f}% of the variation."
        
        if top_performers:
            top_str = ", ".join(str(t) for t in top_performers[:3])
            narrative += f" Top performers include {top_str}."
        
        if bottom_performers:
            bottom_str = ", ".join(str(b) for b in bottom_performers[:3])
            narrative += f" {bottom_str} show opportunities for improvement."
        
        # Add recommendation
        if top_performers and bottom_performers:
            narrative += f" Consider studying what makes {top_performers[0]} successful and applying those learnings to improve {bottom_performers[0]}'s performance."
        
        return narrative
    
    def generate_trend_narrative(
        self,
        metric: str,
        values: List[float],
        dates: Optional[List[str]] = None
    ) -> str:
        """
        Generate narrative about trends over time.
        
        Args:
            metric: Metric name
            values: List of values over time
            dates: Optional list of date labels
            
        Returns:
            Natural language explanation
        """
        if len(values) < 2:
            return f"Insufficient data to analyze {metric} trends."
        
        metric_name = metric.replace('_', ' ').title()
        
        # Calculate trend
        first_half_avg = np.mean(values[:len(values)//2])
        second_half_avg = np.mean(values[len(values)//2:])
        
        if first_half_avg == 0:
            return f"Unable to calculate trend for {metric_name} due to zero values."
        
        trend_pct = ((second_half_avg - first_half_avg) / abs(first_half_avg)) * 100
        
        if trend_pct > 10:
            direction = "increasing"
            direction_verb = "grown"
        elif trend_pct < -10:
            direction = "decreasing"
            direction_verb = "declined"
        else:
            direction = "stable"
            direction_verb = "remained stable"
        
        narrative = f"{metric_name} has been {direction} over the analysis period, with an overall change of {trend_pct:+.1f}%."
        
        # Add recent performance
        if len(values) >= 3:
            recent_change = ((values[-1] - values[-2]) / abs(values[-2])) * 100 if values[-2] != 0 else 0
            if abs(recent_change) > 5:
                narrative += f" In the most recent period, {metric_name} {direction_verb} by {recent_change:+.1f}%."
        
        return narrative
    
    def generate_outlier_narrative(
        self,
        metric: str,
        outlier_value: float,
        expected_range: tuple,
        context: Optional[str] = None
    ) -> str:
        """
        Generate narrative about detected outliers.
        
        Args:
            metric: Metric name
            outlier_value: The outlier value
            expected_range: Tuple of (min, max) expected values
            context: Optional context
            
        Returns:
            Natural language explanation
        """
        metric_name = metric.replace('_', ' ').title()
        min_expected, max_expected = expected_range
        
        if outlier_value > max_expected:
            narrative = f"{metric_name} reached {outlier_value:,.2f}, which is significantly above the expected range of {min_expected:,.2f} to {max_expected:,.2f}."
        else:
            narrative = f"{metric_name} dropped to {outlier_value:,.2f}, which is significantly below the expected range of {min_expected:,.2f} to {max_expected:,.2f}."
        
        if context:
            narrative += f" {context}"
        
        narrative += " This warrants investigation to understand the underlying cause."
        
        return narrative
    
    def generate_executive_summary(
        self,
        analysis_results: Dict[str, Any],
        company_name: Optional[str] = None
    ) -> str:
        """
        Generate complete executive summary from analysis results.
        
        Args:
            analysis_results: Results from run_analysis()
            company_name: Optional company name
            
        Returns:
            Complete executive summary narrative
        """
        company = company_name or self.company_name
        
        summary = f"# Executive Summary: {company}\n\n"
        summary += f"**Generated:** {datetime.now().strftime('%B %d, %Y')}\n\n"
        
        # Data overview
        dq = analysis_results.get('data_quality', {})
        summary += f"## Data Overview\n\n"
        summary += f"This analysis examined {dq.get('total_rows', 0):,} records across {dq.get('total_columns', 0)} variables. "
        summary += f"Data quality score: {100 - dq.get('missing_pct', 0):.0f}% complete.\n\n"
        
        # KPI summary
        kpi_summary = analysis_results.get('kpi_summary', {})
        if kpi_summary:
            summary += f"## Key Performance Indicators\n\n"
            summary += self.generate_kpi_summary(kpi_summary) + "\n\n"
        
        # Key insights
        insights = analysis_results.get('business_insights', [])
        if insights:
            summary += f"## Key Findings\n\n"
            for i, insight in enumerate(insights[:5], 1):
                summary += f"{i}. {insight}\n"
            summary += "\n"
        
        # Correlations
        high_corr = analysis_results.get('correlations', {}).get('high_correlations', [])
        if high_corr:
            summary += f"## Important Relationships\n\n"
            for corr in high_corr[:3]:
                summary += f"• {self.generate_correlation_narrative(corr['feature1'], corr['feature2'], corr['correlation'])}\n\n"
        
        # Recommendations
        summary += f"## Recommended Actions\n\n"
        summary += "Based on this analysis, we recommend the following priorities:\n\n"
        summary += "1. **Review segment performance gaps** - Study top performers to identify best practices\n"
        summary += "2. **Investigate key correlations** - Leverage strong relationships for strategic advantage\n"
        summary += "3. **Address data quality issues** - Improve data collection for better decision-making\n"
        summary += "4. **Implement monitoring dashboards** - Track KPIs in real-time for proactive management\n"
        
        return summary
    
    def generate_email_digest(
        self,
        analysis_results: Dict[str, Any],
        recipient_role: str = "executive"
    ) -> str:
        """
        Generate email digest of analysis results.
        
        Args:
            analysis_results: Analysis results
            recipient_role: Role of recipient (executive, manager, analyst)
            
        Returns:
            Email body
        """
        if recipient_role == "executive":
            # Executive version - brief, action-oriented
            subject = "📊 Weekly Business Intelligence Update"
            
            body = f"""
Good morning,

Here are this week's key business intelligence highlights:

"""
            insights = analysis_results.get('business_insights', [])[:3]
            for i, insight in enumerate(insights, 1):
                body += f"• {insight}\n"
            
            body += f"""

Full report available at: [Link to Dashboard]

Please let me know if you'd like to discuss any of these findings.

Best regards,
Business Intelligence Team
"""
        elif recipient_role == "manager":
            # Manager version - more detail, segment-specific
            subject = "📈 Performance Analysis - Action Required"
            
            body = f"""
Hello,

This week's analysis reveals the following performance insights:

"""
            insights = analysis_results.get('business_insights', [])[:5]
            for i, insight in enumerate(insights, 1):
                body += f"{i}. {insight}\n"
            
            body += f"""

Recommended actions for your team:
1. Review segment performance in your area
2. Identify improvement opportunities
3. Share best practices across teams

Full analysis: [Link to Report]

Regards,
BI Team
"""
        else:
            # Analyst version - detailed, technical
            subject = "📊 Complete Analysis Results"
            
            body = self.generate_executive_summary(analysis_results)
        
        return subject, body
