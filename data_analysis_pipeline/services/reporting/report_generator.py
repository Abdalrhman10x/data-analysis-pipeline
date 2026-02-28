"""
Author: Abdalrhman Morida
Email: abdalrhman30x@gmail.com
GitHub: https://github.com/Abdalrhman10x
------
Report generation utilities - Business-focused and generic.
"""
import pandas as pd
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime


def generate_report(
    df: pd.DataFrame, 
    output_file: Path,
    analysis_results: Optional[Dict[str, Any]] = None,
    business_context: Optional[Dict[str, str]] = None,
    config: Optional[Dict[str, Any]] = None
) -> Path:
    """
    Generate a comprehensive business analysis report.
    
    Args:
        df: Input DataFrame
        output_file: Output file path
        analysis_results: Pre-computed analysis results (optional)
        business_context: Business context like company name, project name, etc.
        config: Configuration dictionary
        
    Returns:
        Path to saved report
    """
    output_file = Path(output_file)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Load config or use defaults
    if config is None:
        config = {}
    
    reporting_config = config.get("reporting", {})
    sections_config = reporting_config.get("sections", {})
    customization_config = reporting_config.get("customization", {})
    
    # Run analysis if not provided
    if analysis_results is None:
        from data_analysis_pipeline.services.analysis.analysis_tools import run_analysis
        analysis_results = run_analysis(df, config=config)
    
    # Default business context
    if business_context is None:
        business_context = {}
    
    company = business_context.get("company", customization_config.get("default_company", "Organization"))
    project = business_context.get("project", customization_config.get("default_project", "Data Analysis"))
    
    numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns.tolist()
    categorical_cols = df.select_dtypes(include=['object', 'category', 'bool']).columns.tolist()
    
    report = []
    
    # Title
    report.append(f"# 📊 {company} - {project}")
    report.append(f"\n**Report Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append(f"\n**Data:** {len(df):,} records | {len(df.columns)} features")
    
    # Executive Summary
    report.append("\n---\n")
    report.append("## 📋 Executive Summary\n")
    
    kpi_summary = analysis_results.get("kpi_summary", {})
    if kpi_summary:
        report.append("### Key Metrics\n")
        for kpi, stats in kpi_summary.items():
            report.append(f"- **{kpi.replace('_', ' ').title()}:** {stats.get('total', 0):,.0f} total | ")
            report.append(f"Avg: {stats.get('mean', 0):,.2f} | Range: {stats.get('min', 0):,.0f} - {stats.get('max', 0):,.0f}\n")
    
    # Key findings
    business_insights = analysis_results.get("business_insights", [])
    if business_insights:
        report.append("\n### Key Findings\n")
        for insight in business_insights[:7]:
            report.append(f"- {insight}\n")
    
    # Data Quality
    report.append("\n---\n")
    report.append("## 🔍 Data Quality Assessment\n")
    
    dq = analysis_results.get("data_quality", {})
    quality_score = 100 - dq.get("missing_pct", 0) - dq.get("duplicate_pct", 0)
    
    report.append(f"\n**Overall Quality Score:** {quality_score:.1f}/100\n")
    report.append(f"- Records: {dq.get('total_rows', 0):,}")
    report.append(f"- Features: {dq.get('total_columns', 0)}")
    report.append(f"- Missing Data: {dq.get('missing_pct', 0):.1f}%")
    report.append(f"- Duplicate Records: {dq.get('duplicate_pct', 0):.1f}%\n")
    
    if dq.get("high_missing_columns"):
        report.append("\n⚠️ Columns with >30% missing data:\n")
        for col in dq["high_missing_columns"]:
            report.append(f"  - `{col}`\n")
    
    # Detailed Statistics
    report.append("\n---\n")
    report.append("## 📈 Detailed Statistics\n")
    
    if numeric_cols:
        report.append("\n### Numeric Features\n")
        report.append(df[numeric_cols].describe().round(2).to_markdown())
    
    if categorical_cols:
        report.append("\n### Categorical Features\n")
        for col in categorical_cols[:10]:
            report.append(f"\n#### {col.replace('_', ' ').title()}\n")
            value_counts = df[col].value_counts().head(10)
            value_counts_df = pd.DataFrame({
                'Value': value_counts.index,
                'Count': value_counts.values,
                'Percentage': (value_counts.values / len(df) * 100).round(1)
            })
            report.append(value_counts_df.to_markdown(index=False))
    
    # Segment Analysis
    seg_analysis = analysis_results.get("segment_analysis", {})
    if seg_analysis:
        report.append("\n---\n")
        report.append("## 🎯 Segment Analysis\n")
        
        for segment_col, metrics in seg_analysis.items():
            report.append(f"\n### By {segment_col.replace('_', ' ').title()}\n")
            
            for metric, data in metrics.items():
                variance = data.get("variance_explained", 0)
                if variance > 0.1:  # Only show meaningful segments
                    report.append(f"\n**{metric}** - Variance Explained: {variance*100:.1f}%\n")
                    
                    top = data.get("top_performers", [])
                    bottom = data.get("bottom_performers", [])
                    
                    if top:
                        top_str = " | ".join(str(t) for t in top[:3])
                        report.append(f"🏆 Top performers: {top_str}\n")
                    if bottom:
                        bottom_str = " | ".join(str(t) for t in bottom[:3])
                        report.append(f"📉 Improvement opportunity: {bottom_str}\n")
    
    # Correlations
    correlations = analysis_results.get("correlations", {})
    high_corr = correlations.get("high_correlations", [])
    if high_corr:
        report.append("\n---\n")
        report.append("## 🔗 Key Relationships\n")
        
        report.append("\n### Strong Correlations\n")
        for corr in high_corr[:5]:
            arrow = "↗️" if corr["relationship"] == "positive" else "↘️"
            report.append(f"- {arrow} **{corr['feature1']}** ↔ **{corr['feature2']}** (r = {corr['correlation']})\n")
    
    # Recommendations
    report.append("\n---\n")
    report.append("## 💡 Business Recommendations\n")
    report.append(generate_recommendations(analysis_results, df))
    
    # Next Steps
    report.append("\n---\n")
    report.append("## 📋 Recommended Next Steps\n")
    report.append("\n- [ ] Review data quality issues identified above\n")
    report.append("- [ ] Investigate top-performing segments for best practices\n")
    report.append("- [ ] Deep-dive analysis on key correlations\n")
    report.append("- [ ] Build predictive models for key metrics\n")
    report.append("- [ ] Set up automated monitoring dashboards\n")
    
    # Save report
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(report))
    
    return output_file


def generate_recommendations(analysis_results: Dict[str, Any], df: pd.DataFrame) -> str:
    """
    Generate actionable business recommendations based on analysis.
    """
    recommendations = []
    
    # Based on KPIs
    kpi_summary = analysis_results.get("kpi_summary", {})
    for kpi, stats in kpi_summary.items():
        if stats.get("non_zero_pct", 100) < 80:
            recommendations.append(
                f"**Improve {kpi.replace('_', ' ')} data capture:** "
                f"Only {stats['non_zero_pct']:.0f}% of records have non-zero values."
            )
    
    # Based on segments
    seg_analysis = analysis_results.get("segment_analysis", {})
    for segment_col, metrics in seg_analysis.items():
        for metric, data in metrics.items():
            if data.get("variance_explained", 0) > 0.3:
                top = data.get("top_performers", [])
                bottom = data.get("bottom_performers", [])
                if top and bottom:
                    recommendations.append(
                        f"**Study {segment_col} performance gap:** "
                        f"Top {segment_col} ({', '.join(str(t) for t in top[:2])}) significantly outperforms "
                        f"bottom performers ({', '.join(str(b) for b in bottom[:2])}). "
                        f"Consider knowledge transfer programs."
                    )
    
    # Based on correlations
    high_corr = analysis_results.get("correlations", {}).get("high_correlations", [])
    for corr in high_corr[:2]:
        if corr["relationship"] == "positive":
            recommendations.append(
                f"**Leverage {corr['feature1']}-{corr['feature2']} relationship:** "
                f"Investing in {corr['feature1']} may drive improvements in {corr['feature2']}."
            )
    
    # Based on data quality
    dq = analysis_results.get("data_quality", {})
    if dq.get("missing_pct", 0) > 5:
        recommendations.append(
            f"**Prioritize data quality:** {dq['missing_pct']:.1f}% missing data affects analysis reliability. "
            "Implement data validation at collection point."
        )
    
    if dq.get("duplicate_pct", 0) > 1:
        recommendations.append(
            f"**Remove duplicate records:** {dq['duplicate_pct']:.1f}% duplicates detected. "
            "Review data ingestion processes."
        )
    
    if not recommendations:
        recommendations.append(
            "**Continue monitoring:** No critical issues detected. "
            "Maintain current data quality and analysis practices."
        )
    
    return "\n\n".join(f"{i+1}. {r}" for i, r in enumerate(recommendations[:5]))


def generate_storytelling_report(
    df: pd.DataFrame,
    insights_list: List[str],
    figures_dir: Path,
    output_file: Path,
    analysis_results: Optional[Dict[str, Any]] = None,
    business_context: Optional[Dict[str, str]] = None,
    config: Optional[Dict[str, Any]] = None
) -> Path:
    """
    Generate an executive storytelling report focused on business narrative.
    
    Args:
        df: Input DataFrame
        insights_list: List of key insights
        figures_dir: Directory containing figure files
        output_file: Output file path
        analysis_results: Pre-computed analysis results
        business_context: Business context for reports
        config: Configuration dictionary
        
    Returns:
        Path to saved report
    """
    output_file = Path(output_file)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Load config or use defaults
    if config is None:
        config = {}
    
    reporting_config = config.get("reporting", {})
    storytelling_config = reporting_config.get("storytelling", {})
    customization_config = reporting_config.get("customization", {})
    
    if business_context is None:
        business_context = {}
    
    company = business_context.get("company", customization_config.get("default_company", "Leadership Team"))
    
    report = []
    report.append("# 📖 Executive Data Story")
    report.append(f"\n**Prepared for:** {company}")
    report.append(f"\n**Date:** {datetime.now().strftime('%B %Y')}")
    
    # The Hook - Executive Summary
    report.append("\n---\n")
    report.append("## 🎯 The Bottom Line\n")
    
    if analysis_results:
        kpi_summary = analysis_results.get("kpi_summary", {})
        if kpi_summary:
            report.append("\n### Performance Snapshot\n")
            for kpi, stats in list(kpi_summary.items())[:4]:
                report.append(f"| Metric | Total | Average | Range |")
                report.append(f"|--------|-------|---------|-------|")
                report.append(f"| {kpi.replace('_', ' ').title()} | {stats.get('total', 0):,.0f} | {stats.get('mean', 0):,.1f} | {stats.get('min', 0):,.0f} - {stats.get('max', 0):,.0f} |\n")
    
    # The Story - Key Insights
    report.append("\n---\n")
    report.append("## 📋 What the Data Tells Us\n")
    
    if insights_list:
        report.append("\n### Key Insights\n")
        for i, insight in enumerate(insights_list[:8], 1):
            report.append(f"{i}. {insight}\n")
    
    # The Evidence - Visualizations
    report.append("\n---\n")
    report.append("## 📊 Visual Evidence\n")
    
    if figures_dir.exists():
        figures = sorted(figures_dir.glob("*.png"))
        if figures:
            report.append("\nThe following visualizations support our findings:\n")
            for fig in figures[:8]:
                title = fig.stem.replace('_', ' ').title()
                report.append(f"\n### {title}\n")
                report.append(f"![{title}]({fig.name})\n")
    
    # The Opportunity - Segment Insights
    if analysis_results:
        seg_analysis = analysis_results.get("segment_analysis", {})
        if seg_analysis:
            report.append("\n---\n")
            report.append("## 🎯 Where to Focus\n")
            
            for segment_col, metrics in list(seg_analysis.items())[:3]:
                report.append(f"\n### By {segment_col.replace('_', ' ').title()}\n")
                
                for metric, data in list(metrics.items())[:2]:
                    top = data.get("top_performers", [])
                    bottom = data.get("bottom_performers", [])
                    
                    if top:
                        report.append(f"**Excellence:** {', '.join(str(t) for t in top[:3])} lead in {metric.replace('_', ' ')}\n")
                    if bottom:
                        report.append(f"**Opportunity:** {', '.join(str(b) for b in bottom[:3])} have room for improvement\n")
    
    # The Action - Recommendations
    report.append("\n---\n")
    report.append("## ✅ Recommended Actions\n")
    
    if analysis_results:
        recommendations = generate_recommendations(analysis_results, df)
        report.append(f"\n{recommendations}\n")
    
    # The Commitment - Next Steps
    report.append("\n---\n")
    report.append("## 📅 Action Plan\n")
    report.append("\n| Priority | Action | Owner | Timeline |")
    report.append("|----------|--------|-------|----------|")
    report.append("| 🔴 High | Review data quality issues | Data Team | 1 week |")
    report.append("| 🟡 Medium | Investigate top performers | Operations | 2 weeks |")
    report.append("| 🟢 Low | Build monitoring dashboard | Analytics | 1 month |")
    
    # Closing
    report.append("\n---\n")
    report.append("*This report was generated automatically. For questions, contact your data analytics team.*\n")
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(report))
    
    return output_file
