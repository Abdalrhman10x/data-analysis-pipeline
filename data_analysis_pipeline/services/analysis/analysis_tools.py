"""
Author: Abdalrhman Morida
Email: abdalrhman30x@gmail.com
GitHub: https://github.com/Abdalrhman10x
------
Comprehensive business-value analysis tools for statistical analysis and actionable insights.
Generic for any dataset with focus on business decision support.
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple, Union
from datetime import datetime
import warnings

warnings.filterwarnings('ignore')


def run_analysis(df: pd.DataFrame, target_col: Optional[str] = None, config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Main entry point that runs comprehensive analysis on any DataFrame.
    Returns a comprehensive dictionary with all analysis results.

    Args:
        df: Input DataFrame to analyze
        target_col: Optional target variable for supervised analysis
        config: Optional configuration dictionary

    Returns:
        Dictionary containing all analysis results with keys:
        - summary_stats, correlations, key_insights, business_insights, data_quality
        - segment_analysis, kpi_summary, executive_summary, data_profiling
        - anomaly_detection, statistical_tests, risk_assessment
        - opportunity_analysis, actionable_recommendations, benchmark_analysis
        - trend_analysis, value_distribution
    """
    if config is None:
        config = {}

    # Initialize results structure
    results: Dict[str, Any] = {
        "summary_stats": {},
        "correlations": {},
        "key_insights": [],
        "business_insights": [],
        "data_quality": {},
        "segment_analysis": {},
        "kpi_summary": {},
        "executive_summary": {},
        "data_profiling": {},
        "anomaly_detection": {},
        "statistical_tests": {},
        "risk_assessment": {},
        "opportunity_analysis": {},
        "actionable_recommendations": [],
        "benchmark_analysis": {},
        "trend_analysis": {},
        "value_distribution": {}
    }

    # Identify column types
    numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns.tolist()
    categorical_cols = df.select_dtypes(include=['object', 'category', 'bool']).columns.tolist()
    datetime_cols = df.select_dtypes(include=['datetime64', 'datetime']).columns.tolist()

    # 1. Detect and summarize KPIs
    kpi_candidates = detect_kpis(df, numeric_cols)
    results["kpi_summary"] = summarize_kpis(df, kpi_candidates)

    # 2. Summary statistics
    if numeric_cols:
        results["summary_stats"]["numeric"] = df[numeric_cols].describe().to_dict()
        # Add additional numeric stats
        for col in numeric_cols:
            results["summary_stats"]["numeric"][col].update({
                "skewness": round(df[col].skew(), 4),
                "kurtosis": round(df[col].kurtosis(), 4),
                "null_count": int(df[col].isnull().sum()),
                "null_percentage": round(df[col].isnull().mean() * 100, 2)
            })

    if categorical_cols:
        results["summary_stats"]["categorical"] = {}
        for col in categorical_cols:
            value_counts = df[col].value_counts()
            results["summary_stats"]["categorical"][col] = {
                "unique_count": int(df[col].nunique()),
                "top_values": value_counts.head(10).to_dict(),
                "mode": str(df[col].mode().iloc[0]) if len(df[col].mode()) > 0 else None,
                "null_count": int(df[col].isnull().sum()),
                "null_percentage": round(df[col].isnull().mean() * 100, 2)
            }

    # 3. Correlation analysis
    if len(numeric_cols) > 1:
        corr_matrix = df[numeric_cols].corr()
        results["correlations"] = {
            "matrix": corr_matrix.to_dict(),
            "high_correlations": find_high_correlations(corr_matrix),
            "target_correlations": find_target_correlations(corr_matrix, target_col) if target_col else []
        }

    # 4. Segment analysis
    if categorical_cols and numeric_cols:
        results["segment_analysis"] = analyze_segments(df, categorical_cols, numeric_cols)

    # 5. Data quality assessment
    results["data_quality"] = assess_data_quality(df)

    # 6. Data profiling
    results["data_profiling"] = profile_data(df)

    # 7. Anomaly detection
    results["anomaly_detection"] = detect_anomalies(df, numeric_cols)

    # 8. Statistical tests
    results["statistical_tests"] = perform_statistical_tests(df, numeric_cols, categorical_cols, target_col)

    # 9. Risk assessment
    results["risk_assessment"] = assess_business_risks(df, results, kpi_candidates)

    # 10. Opportunity analysis
    results["opportunity_analysis"] = identify_opportunities(df, results, kpi_candidates)

    # 11. Benchmark analysis
    results["benchmark_analysis"] = create_benchmarks(df, numeric_cols, kpi_candidates)

    # 12. Trend analysis
    results["trend_analysis"] = analyze_trends(df, numeric_cols, datetime_cols)

    # 13. Value distribution analysis
    results["value_distribution"] = analyze_value_distributions(df, numeric_cols, categorical_cols)

    # 14. Generate insights
    results["key_insights"] = generate_insights(df, numeric_cols, categorical_cols, results)
    results["business_insights"] = generate_business_insights(df, results, kpi_candidates)

    # 15. Actionable recommendations
    results["actionable_recommendations"] = generate_actionable_recommendations(df, results, kpi_candidates)

    # 16. Executive summary
    results["executive_summary"] = create_executive_summary(df, results, kpi_candidates)

    return results


def detect_kpis(df: pd.DataFrame, numeric_cols: List[str]) -> List[str]:
    """
    Auto-detect potential KPIs based on column names and value patterns.

    Args:
        df: Input DataFrame
        numeric_cols: List of numeric column names

    Returns:
        List of detected KPI column names
    """
    kpi_keywords = [
        'revenue', 'sales', 'profit', 'cost', 'price', 'amount', 'value',
        'quantity', 'score', 'rating', 'salary', 'bonus', 'budget',
        'margin', 'growth', 'return', 'yield', 'conversion', 'churn',
        'retention', 'lifetime', 'acquisition', 'engagement', 'performance',
        'efficiency', 'productivity', 'utilization', 'capacity', 'throughput'
    ]
    exclude_keywords = ['id', 'index', 'key', 'code', 'num', 'count', 'flag', 'indicator']

    kpi_candidates = []
    kpi_scores = []

    for col in numeric_cols:
        col_lower = col.lower()

        # Skip excluded columns
        if any(kw in col_lower for kw in exclude_keywords):
            continue

        score = 0

        # Score based on keyword matching
        for kw in kpi_keywords:
            if kw in col_lower:
                score += 3

        # Score based on value characteristics (positive values suggest metrics)
        if (df[col] >= 0).mean() > 0.8:
            score += 1

        # Score based on variability (KPIs typically have variation)
        if df[col].std() > 0 and df[col].notna().sum() > 0:
            cv = df[col].std() / abs(df[col].mean()) if df[col].mean() != 0 else 0
            if 0.1 < cv < 5:  # Reasonable coefficient of variation
                score += 1

        # Score based on column name patterns
        if col_lower.endswith('_total') or col_lower.startswith('total_'):
            score += 2
        if col_lower.endswith('_avg') or col_lower.startswith('avg_'):
            score += 2
        if col_lower.endswith('_rate') or col_lower.startswith('rate_'):
            score += 2

        if score > 0:
            kpi_candidates.append(col)
            kpi_scores.append(score)

    # Sort by score and return top candidates
    if kpi_scores:
        sorted_indices = np.argsort(kpi_scores)[::-1]
        kpi_candidates = [kpi_candidates[i] for i in sorted_indices]

    return kpi_candidates[:10]


def summarize_kpis(df: pd.DataFrame, kpi_cols: List[str]) -> Dict[str, Any]:
    """
    Generate comprehensive summary statistics for KPIs.

    Args:
        df: Input DataFrame
        kpi_cols: List of KPI column names

    Returns:
        Dictionary with detailed KPI statistics
    """
    kpi_summary = {}

    for col in kpi_cols:
        if col not in df.columns or df[col].isnull().all():
            continue

        col_data = df[col].dropna()
        if len(col_data) == 0:
            continue

        # Calculate percentiles
        percentiles = col_data.quantile([0.05, 0.25, 0.5, 0.75, 0.95])

        kpi_summary[col] = {
            "mean": round(float(col_data.mean()), 4),
            "median": round(float(col_data.median()), 4),
            "std": round(float(col_data.std()), 4),
            "min": round(float(col_data.min()), 4),
            "max": round(float(col_data.max()), 4),
            "total": round(float(col_data.sum()), 4),
            "count": int(len(col_data)),
            "null_count": int(df[col].isnull().sum()),
            "null_percentage": round(float(df[col].isnull().mean() * 100), 2),
            "p5": round(float(percentiles.iloc[0]), 4),
            "p25": round(float(percentiles.iloc[1]), 4),
            "p50": round(float(percentiles.iloc[2]), 4),
            "p75": round(float(percentiles.iloc[3]), 4),
            "p95": round(float(percentiles.iloc[4]), 4),
            "skewness": round(float(col_data.skew()), 4),
            "kurtosis": round(float(col_data.kurtosis()), 4),
            "coefficient_of_variation": round(float(col_data.std() / col_data.mean()), 4) if col_data.mean() != 0 else None,
            "positive_values_pct": round(float((col_data > 0).mean() * 100), 2),
            "negative_values_pct": round(float((col_data < 0).mean() * 100), 2),
            "zero_values_pct": round(float((col_data == 0).mean() * 100), 2)
        }

    return kpi_summary


def find_high_correlations(corr_matrix: pd.DataFrame, threshold: float = 0.7) -> List[Dict[str, Any]]:
    """
    Find highly correlated feature pairs.

    Args:
        corr_matrix: Correlation matrix DataFrame
        threshold: Minimum absolute correlation threshold

    Returns:
        List of dictionaries with correlation details
    """
    high_corr = []
    columns = corr_matrix.columns.tolist()

    for i in range(len(columns)):
        for j in range(i + 1, len(columns)):
            corr_val = corr_matrix.iloc[i, j]
            if abs(corr_val) >= threshold:
                # Determine correlation strength
                abs_corr = abs(corr_val)
                if abs_corr >= 0.9:
                    strength = "very_strong"
                elif abs_corr >= 0.7:
                    strength = "strong"
                elif abs_corr >= 0.5:
                    strength = "moderate"
                else:
                    strength = "weak"

                high_corr.append({
                    "feature1": columns[i],
                    "feature2": columns[j],
                    "correlation": round(float(corr_val), 4),
                    "relationship": "positive" if corr_val > 0 else "negative",
                    "strength": strength,
                    "r_squared": round(float(corr_val ** 2), 4)
                })

    return sorted(high_corr, key=lambda x: abs(x["correlation"]), reverse=True)


def find_target_correlations(corr_matrix: pd.DataFrame, target_col: str, min_correlation: float = 0.3) -> List[Dict[str, Any]]:
    """
    Find correlations with a target variable.

    Args:
        corr_matrix: Correlation matrix DataFrame
        target_col: Target variable column name
        min_correlation: Minimum absolute correlation threshold

    Returns:
        List of dictionaries with target correlation details
    """
    target_corrs = []

    if target_col not in corr_matrix.columns:
        return target_corrs

    for col in corr_matrix.columns:
        if col != target_col:
            corr_val = corr_matrix.loc[target_col, col]
            if abs(corr_val) >= min_correlation:
                # Determine correlation strength
                abs_corr = abs(corr_val)
                if abs_corr >= 0.7:
                    strength = "strong"
                elif abs_corr >= 0.5:
                    strength = "moderate"
                else:
                    strength = "weak"

                target_corrs.append({
                    "feature": col,
                    "correlation": round(float(corr_val), 4),
                    "relationship": "positive" if corr_val > 0 else "negative",
                    "strength": strength,
                    "variance_explained": round(float(corr_val ** 2), 4)
                })

    return sorted(target_corrs, key=lambda x: abs(x["correlation"]), reverse=True)


def analyze_segments(df: pd.DataFrame, categorical_cols: List[str], numeric_cols: List[str],
                     min_segment_size: int = 10, max_categories: int = 20) -> Dict[str, Any]:
    """
    Analyze how metrics vary across categorical segments.

    Args:
        df: Input DataFrame
        categorical_cols: List of categorical column names
        numeric_cols: List of numeric column names to analyze
        min_segment_size: Minimum segment size to include
        max_categories: Maximum number of categories to analyze

    Returns:
        Dictionary with segment analysis results
    """
    segment_analysis = {}

    for cat_col in categorical_cols:
        # Skip boolean columns and high-cardinality columns
        if df[cat_col].dtype == 'bool':
            continue
        if df[cat_col].nunique() > max_categories or df[cat_col].nunique() < 2:
            continue

        # Skip columns that look like IDs
        if '_' in cat_col:
            base = cat_col.split('_')[0]
            if base in df.columns and df[base].dtype not in ['int64', 'float64']:
                if df[base].nunique() > max_categories:
                    continue

        segment_data = {}

        for num_col in numeric_cols[:10]:  # Limit to first 10 numeric columns
            if num_col not in df.columns:
                continue

            # Group by category and calculate statistics
            grouped = df.groupby(cat_col)[num_col].agg([
                'mean', 'median', 'std', 'min', 'max', 'count', 'sum'
            ]).dropna()

            if len(grouped) < 2:
                continue

            # Filter by minimum segment size
            grouped = grouped[grouped['count'] >= min_segment_size]

            if len(grouped) < 2:
                continue

            # Calculate additional metrics
            grouped['cv'] = grouped['std'] / grouped['mean'].replace(0, np.nan)
            grouped['range'] = grouped['max'] - grouped['min']

            # Identify top and bottom performers
            top_performers = grouped.nlargest(min(3, len(grouped)), 'mean').index.tolist()
            bottom_performers = grouped.nsmallest(min(3, len(grouped)), 'mean').index.tolist()

            # Calculate variance explained by segment
            total_variance = df[num_col].var()
            if total_variance > 0:
                between_variance = grouped['mean'].var() * grouped['count'].mean()
                variance_explained = round(float(min(1, between_variance / total_variance)), 4)
            else:
                variance_explained = 0

            segment_data[num_col] = {
                "top_performers": [str(t) for t in top_performers],
                "bottom_performers": [str(b) for b in bottom_performers],
                "variance_explained": variance_explained,
                "segment_count": len(grouped),
                "statistics": grouped[['mean', 'median', 'std', 'count', 'sum']].to_dict()
            }

        if segment_data:
            segment_analysis[cat_col] = segment_data

    return segment_analysis


def assess_data_quality(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Comprehensive data quality assessment.

    Args:
        df: Input DataFrame

    Returns:
        Dictionary with detailed data quality metrics
    """
    total_rows = len(df)
    total_cols = len(df.columns)
    total_cells = total_rows * total_cols

    # Missing values
    missing_by_col = df.isnull().sum()
    missing_cells = missing_by_col.sum()

    # Duplicate detection
    duplicate_rows = df.duplicated().sum()

    # Column-level quality metrics
    column_quality = {}
    for col in df.columns:
        col_data = df[col]
        null_count = int(col_data.isnull().sum())
        unique_count = int(col_data.nunique())

        column_quality[col] = {
            "dtype": str(col_data.dtype),
            "null_count": null_count,
            "null_percentage": round(float(null_count / total_rows * 100), 2),
            "unique_count": unique_count,
            "unique_percentage": round(float(unique_count / total_rows * 100), 2),
            "completeness_score": round(float((1 - null_count / total_rows) * 100), 2)
        }

        # Add type-specific metrics
        if col_data.dtype in ['int64', 'float64']:
            col_numeric = col_data.dropna()
            if len(col_numeric) > 0:
                column_quality[col].update({
                    "min": float(col_numeric.min()),
                    "max": float(col_numeric.max()),
                    "mean": round(float(col_numeric.mean()), 4),
                    "has_negative": bool((col_numeric < 0).any()),
                    "has_zero": bool((col_numeric == 0).any())
                })
        elif col_data.dtype in ['object', 'category']:
            col_str = col_data.dropna().astype(str)
            if len(col_str) > 0:
                column_quality[col].update({
                    "avg_length": round(float(col_str.str.len().mean()), 2),
                    "max_length": int(col_str.str.len().max()),
                    "has_whitespace": bool(col_str.str.contains(r'^\s|\s$', regex=True).any())
                })

    # Calculate overall quality score
    completeness = (1 - missing_cells / total_cells) * 100 if total_cells > 0 else 0
    uniqueness = (1 - duplicate_rows / total_rows) * 100 if total_rows > 0 else 0
    overall_quality = round((completeness + uniqueness) / 2, 2)

    # Quality flags
    quality_flags = []
    if missing_cells / total_cells > 0.1:
        quality_flags.append("HIGH_MISSING_VALUES")
    if duplicate_rows / total_rows > 0.05:
        quality_flags.append("SIGNIFICANT_DUPLICATES")
    for col, metrics in column_quality.items():
        if metrics["null_percentage"] > 50:
            quality_flags.append(f"CRITICAL_MISSING_{col}")
        if metrics.get("unique_percentage", 100) < 1 and metrics["unique_count"] == 1:
            quality_flags.append(f"CONSTANT_COLUMN_{col}")

    return {
        "total_rows": total_rows,
        "total_columns": total_cols,
        "total_cells": total_cells,
        "missing_cells": int(missing_cells),
        "missing_percentage": round(float(missing_cells / total_cells * 100), 2) if total_cells > 0 else 0,
        "duplicate_rows": int(duplicate_rows),
        "duplicate_percentage": round(float(duplicate_rows / total_rows * 100), 2) if total_rows > 0 else 0,
        "columns_with_missing": [col for col in df.columns if df[col].isnull().any()],
        "overall_quality_score": overall_quality,
        "completeness_score": round(float(completeness), 2),
        "uniqueness_score": round(float(uniqueness), 2),
        "quality_flags": quality_flags,
        "column_quality": column_quality
    }


def generate_insights(df: pd.DataFrame, numeric_cols: List[str], categorical_cols: List[str],
                      results: Dict[str, Any]) -> List[str]:
    """
    Generate technical insights from analysis results.

    Args:
        df: Input DataFrame
        numeric_cols: List of numeric column names
        categorical_cols: List of categorical column names
        results: Dictionary containing analysis results

    Returns:
        List of technical insight strings
    """
    insights = []

    # Dataset overview
    insights.append(f"Dataset contains {len(df):,} records across {len(df.columns)} features")

    # Data quality insights
    dq = results.get("data_quality", {})
    if dq.get("missing_percentage", 0) > 0:
        insights.append(f"Data completeness: {100 - dq['missing_percentage']:.1f}% ({dq.get('missing_cells', 0):,} missing values)")
    if dq.get("duplicate_percentage", 0) > 0:
        insights.append(f"Duplicate records: {dq['duplicate_percentage']:.1f}% ({dq.get('duplicate_rows', 0):,} rows)")

    # Numeric column insights
    for col in numeric_cols[:5]:
        if col in df.columns and df[col].std() > 0:
            mean_val = df[col].mean()
            std_val = df[col].std()
            cv = (std_val / abs(mean_val)) * 100 if mean_val != 0 else 0

            if cv > 100:
                insights.append(f"Extreme variability in '{col}' (CV={cv:.0f}%)")
            elif cv > 50:
                insights.append(f"High variability in '{col}' (CV={cv:.0f}%)")

            skewness = df[col].skew()
            if abs(skewness) > 2:
                direction = "right" if skewness > 0 else "left"
                insights.append(f"Strong {direction} skew in '{col}' (skewness={skewness:.2f})")
            elif abs(skewness) > 1:
                direction = "right" if skewness > 0 else "left"
                insights.append(f"Moderate {direction} skew in '{col}' (skewness={skewness:.2f})")

    # Correlation insights
    high_corr = results.get("correlations", {}).get("high_correlations", [])
    if high_corr:
        top_corr = high_corr[0]
        insights.append(
            f"Strong {top_corr['relationship']} correlation detected: "
            f"{top_corr['feature1']} <-> {top_corr['feature2']} (r={top_corr['correlation']:.3f})"
        )
        if len(high_corr) > 2:
            insights.append(f"Total of {len(high_corr)} highly correlated feature pairs identified")

    # Segment insights
    seg_analysis = results.get("segment_analysis", {})
    for segment_col, seg_data in list(seg_analysis.items())[:3]:
        for metric, data in list(seg_data.items())[:2]:
            if data.get("variance_explained", 0) > 0.3:
                insights.append(
                    f"'{segment_col}' explains {data['variance_explained']*100:.1f}% of variance in '{metric}'"
                )

    # Anomaly insights
    anomalies = results.get("anomaly_detection", {})
    if anomalies.get("total_anomalies", 0) > 0:
        insights.append(
            f"Anomaly detection identified {anomalies['total_anomalies']} potential outliers "
            f"({anomalies.get('anomaly_percentage', 0):.1f}% of data)"
        )

    return insights


def generate_business_insights(df: pd.DataFrame, results: Dict[str, Any],
                               kpi_cols: List[str]) -> List[str]:
    """
    Generate business-focused insights from analysis results.

    Args:
        df: Input DataFrame
        results: Dictionary containing analysis results
        kpi_cols: List of KPI column names

    Returns:
        List of business insight strings
    """
    insights = []

    # KPI summary insights
    kpi_summary = results.get("kpi_summary", {})
    for kpi, stats in kpi_summary.items():
        total = stats.get("total", 0)
        mean_val = stats.get("mean", 0)
        median_val = stats.get("median", 0)

        if total:
            insights.append(f"Total {kpi.replace('_', ' ')}: {total:,.0f}")

        # Compare mean vs median for distribution insight
        if mean_val and median_val:
            if mean_val > median_val * 1.2:
                insights.append(f"{kpi.replace('_', ' ').title()} shows right-skewed distribution (mean > median)")
            elif mean_val < median_val * 0.8:
                insights.append(f"{kpi.replace('_', ' ').title()} shows left-skewed distribution (mean < median)")

    # Segment performance insights
    seg_analysis = results.get("segment_analysis", {})
    for segment_col, seg_data in seg_analysis.items():
        for metric, data in seg_data.items():
            if metric in kpi_cols or any(kw in metric.lower() for kw in ['revenue', 'sales', 'profit', 'cost']):
                top = data.get("top_performers", [])
                bottom = data.get("bottom_performers", [])
                if top and bottom:
                    insights.append(
                        f"Top performing {segment_col} for {metric}: {', '.join(str(t) for t in top[:3])}"
                    )
                    insights.append(
                        f"Underperforming {segment_col} for {metric}: {', '.join(str(b) for b in bottom[:3])}"
                    )

    # Correlation-based business insights
    correlations = results.get("correlations", {})
    high_corr = correlations.get("high_correlations", [])
    for corr in high_corr[:5]:
        if corr["strength"] in ["very_strong", "strong"]:
            insights.append(
                f"Business relationship: {corr['feature1'].replace('_', ' ')} and "
                f"{corr['feature2'].replace('_', ' ')} move together ({corr['correlation']:.1%} correlation)"
            )

    # Risk insights
    risk = results.get("risk_assessment", {})
    if risk.get("overall_risk_score", 0) > 60:
        insights.append(f"ALERT: High business risk detected (score: {risk['overall_risk_score']}/100)")
    elif risk.get("overall_risk_score", 0) > 40:
        insights.append(f"WARNING: Moderate business risk detected (score: {risk['overall_risk_score']}/100)")

    # Opportunity insights
    opportunities = results.get("opportunity_analysis", {})
    if opportunities.get("high_potential_segments"):
        insights.append(
            f"High-potential segments identified: "
            f"{', '.join(str(s) for s in opportunities['high_potential_segments'][:3])}"
        )

    return insights


def compare_groups(df: pd.DataFrame, group_col: str, value_col: str,
                   test: str = "anova") -> Dict[str, Any]:
    """
    Compare values across groups using statistical tests.

    Args:
        df: Input DataFrame
        group_col: Column name for grouping
        value_col: Column name for values to compare
        test: Statistical test to use ("anova", "kruskal", "ttest")

    Returns:
        Dictionary with group comparison results
    """
    groups = df[group_col].dropna().unique()

    if len(groups) < 2:
        return {"error": "Need at least 2 groups", "groups_found": len(groups)}

    # Collect group values
    group_values = []
    group_stats = []
    for g in groups:
        vals = df[df[group_col] == g][value_col].dropna()
        if len(vals) > 0:
            group_values.append(vals)
            group_stats.append({
                "group": str(g),
                "mean": round(float(vals.mean()), 4),
                "median": round(float(vals.median()), 4),
                "std": round(float(vals.std()), 4),
                "count": int(len(vals)),
                "min": round(float(vals.min()), 4),
                "max": round(float(vals.max()), 4)
            })

    if len(group_values) < 2:
        return {"error": "Need at least 2 groups with data", "groups_found": len(group_values)}

    result = {
        "group_column": group_col,
        "value_column": value_col,
        "groups": [str(g) for g in groups],
        "group_statistics": group_stats
    }

    # Perform statistical tests
    try:
        from scipy import stats

        if test == "anova" or (test == "auto" and len(group_values) > 2):
            # ANOVA test
            f_stat, p_val = stats.f_oneway(*group_values)
            result.update({
                "test_type": "ANOVA",
                "f_statistic": round(float(f_stat), 4),
                "p_value": round(float(p_val), 6),
                "significant": bool(p_val < 0.05),
                "significance_level": 0.05
            })

        elif test == "ttest" or (test == "auto" and len(group_values) == 2):
            # T-test
            t_stat, p_val = stats.ttest_ind(group_values[0], group_values[1], equal_var=False)
            result.update({
                "test_type": "Welch's t-test",
                "t_statistic": round(float(t_stat), 4),
                "p_value": round(float(p_val), 6),
                "significant": bool(p_val < 0.05),
                "significance_level": 0.05
            })

        elif test == "kruskal":
            # Kruskal-Wallis test (non-parametric)
            h_stat, p_val = stats.kruskal(*group_values)
            result.update({
                "test_type": "Kruskal-Wallis",
                "h_statistic": round(float(h_stat), 4),
                "p_value": round(float(p_val), 6),
                "significant": bool(p_val < 0.05),
                "significance_level": 0.05
            })

    except ImportError:
        result["test_error"] = "scipy not available for statistical tests"
    except Exception as e:
        result["test_error"] = str(e)

    return result


def profile_data(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Comprehensive column-level data profiling.

    Args:
        df: Input DataFrame

    Returns:
        Dictionary with detailed column profiles
    """
    profiles = {}

    for col in df.columns:
        col_data = df[col]
        dtype = str(col_data.dtype)
        null_count = int(col_data.isnull().sum())
        non_null_count = int(col_data.notna().sum())

        profile = {
            "dtype": dtype,
            "total_count": len(col_data),
            "null_count": null_count,
            "non_null_count": non_null_count,
            "null_percentage": round(float(null_count / len(col_data) * 100), 2),
            "unique_count": int(col_data.nunique()),
            "unique_percentage": round(float(col_data.nunique() / len(col_data) * 100), 2),
            "quality_flags": []
        }

        # Numeric column profiling
        if dtype in ['int64', 'float64', 'int32', 'float32']:
            col_numeric = col_data.dropna()
            if len(col_numeric) > 0:
                profile["numeric_stats"] = {
                    "mean": round(float(col_numeric.mean()), 4),
                    "std": round(float(col_numeric.std()), 4),
                    "min": float(col_numeric.min()),
                    "max": float(col_numeric.max()),
                    "median": float(col_numeric.median()),
                    "p25": float(col_numeric.quantile(0.25)),
                    "p75": float(col_numeric.quantile(0.75)),
                    "skewness": round(float(col_numeric.skew()), 4),
                    "kurtosis": round(float(col_numeric.kurtosis()), 4),
                    "sum": float(col_numeric.sum()),
                    "positive_count": int((col_numeric > 0).sum()),
                    "negative_count": int((col_numeric < 0).sum()),
                    "zero_count": int((col_numeric == 0).sum())
                }

                # Quality flags for numeric
                if profile["numeric_stats"]["skewness"] > 2:
                    profile["quality_flags"].append("HIGHLY_SKEWED_RIGHT")
                elif profile["numeric_stats"]["skewness"] < -2:
                    profile["quality_flags"].append("HIGHLY_SKEWED_LEFT")
                if (col_numeric == 0).mean() > 0.5:
                    profile["quality_flags"].append("SPARSE_ZEROS")
                if profile["numeric_stats"]["std"] == 0:
                    profile["quality_flags"].append("CONSTANT_VALUE")

        # Categorical column profiling
        elif dtype in ['object', 'category', 'bool']:
            col_str = col_data.dropna().astype(str)
            if len(col_str) > 0:
                value_counts = col_str.value_counts()
                top_values = value_counts.head(10).to_dict()

                profile["categorical_stats"] = {
                    "mode": str(col_data.mode().iloc[0]) if len(col_data.mode()) > 0 else None,
                    "mode_frequency": int(value_counts.iloc[0]) if len(value_counts) > 0 else 0,
                    "mode_frequency_pct": round(float(value_counts.iloc[0] / len(col_str) * 100), 2) if len(value_counts) > 0 else 0,
                    "top_values": top_values,
                    "avg_string_length": round(float(col_str.str.len().mean()), 2),
                    "max_string_length": int(col_str.str.len().max()),
                    "min_string_length": int(col_str.str.len().min())
                }

                # Quality flags for categorical
                if profile["unique_percentage"] < 1:
                    profile["quality_flags"].append("LOW_CARDINALITY")
                if profile["unique_percentage"] > 90:
                    profile["quality_flags"].append("HIGH_CARDINALITY")
                if profile["categorical_stats"]["mode_frequency_pct"] > 80:
                    profile["quality_flags"].append("DOMINANT_CATEGORY")

        profiles[col] = profile

    # Summary statistics
    summary = {
        "total_columns": len(df.columns),
        "numeric_columns": sum(1 for p in profiles.values() if "numeric_stats" in p),
        "categorical_columns": sum(1 for p in profiles.values() if "categorical_stats" in p),
        "columns_with_nulls": sum(1 for p in profiles.values() if p["null_count"] > 0),
        "columns_with_flags": sum(1 for p in profiles.values() if len(p["quality_flags"]) > 0)
    }

    return {
        "summary": summary,
        "columns": profiles
    }


def detect_anomalies(df: pd.DataFrame, numeric_cols: List[str],
                     z_threshold: float = 3.0, iqr_multiplier: float = 1.5,
                     method: str = "both") -> Dict[str, Any]:
    """
    Anomaly detection using z-score and IQR methods.

    Args:
        df: Input DataFrame
        numeric_cols: List of numeric column names to analyze
        z_threshold: Z-score threshold for anomaly detection
        iqr_multiplier: IQR multiplier for anomaly detection
        method: Detection method ("zscore", "iqr", "both")

    Returns:
        Dictionary with anomaly detection results
    """
    anomaly_results = {
        "method": method,
        "parameters": {
            "z_threshold": z_threshold,
            "iqr_multiplier": iqr_multiplier
        },
        "columns_analyzed": [],
        "anomalies_by_column": {},
        "total_anomalies": 0,
        "anomaly_percentage": 0.0
    }

    total_cells = 0
    total_anomalies = 0

    for col in numeric_cols:
        if col not in df.columns:
            continue

        col_data = df[col].dropna()
        if len(col_data) < 10:  # Need minimum data for anomaly detection
            continue

        anomaly_results["columns_analyzed"].append(col)
        col_anomalies = {"zscore": [], "iqr": [], "combined": []}

        # Z-score method
        if method in ["zscore", "both"]:
            mean_val = col_data.mean()
            std_val = col_data.std()
            if std_val > 0:
                z_scores = np.abs((col_data - mean_val) / std_val)
                z_anomalies = (z_scores > z_threshold).sum()
                col_anomalies["zscore"] = {
                    "count": int(z_anomalies),
                    "percentage": round(float(z_anomalies / len(col_data) * 100), 2),
                    "threshold": z_threshold,
                    "mean": round(float(mean_val), 4),
                    "std": round(float(std_val), 4)
                }

        # IQR method
        if method in ["iqr", "both"]:
            q1 = col_data.quantile(0.25)
            q3 = col_data.quantile(0.75)
            iqr = q3 - q1
            lower_bound = q1 - iqr_multiplier * iqr
            upper_bound = q3 + iqr_multiplier * iqr
            iqr_anomalies = ((col_data < lower_bound) | (col_data > upper_bound)).sum()
            col_anomalies["iqr"] = {
                "count": int(iqr_anomalies),
                "percentage": round(float(iqr_anomalies / len(col_data) * 100), 2),
                "lower_bound": round(float(lower_bound), 4),
                "upper_bound": round(float(upper_bound), 4),
                "q1": round(float(q1), 4),
                "q3": round(float(q3), 4),
                "iqr": round(float(iqr), 4)
            }

        # Combined (union of both methods)
        if method == "both":
            z_count = col_anomalies["zscore"].get("count", 0)
            iqr_count = col_anomalies["iqr"].get("count", 0)
            # Estimate combined as max of both (conservative)
            combined_count = max(z_count, iqr_count)
            col_anomalies["combined"] = {
                "count": combined_count,
                "percentage": round(float(combined_count / len(col_data) * 100), 2)
            }
            total_anomalies += combined_count
        elif method == "zscore":
            total_anomalies += col_anomalies["zscore"].get("count", 0)
        elif method == "iqr":
            total_anomalies += col_anomalies["iqr"].get("count", 0)

        total_cells += len(col_data)
        anomaly_results["anomalies_by_column"][col] = col_anomalies

    anomaly_results["total_anomalies"] = total_anomalies
    anomaly_results["anomaly_percentage"] = round(float(total_anomalies / total_cells * 100), 2) if total_cells > 0 else 0

    # Add severity assessment
    if anomaly_results["anomaly_percentage"] > 10:
        anomaly_results["severity"] = "HIGH"
        anomaly_results["recommendation"] = "Investigate data quality and potential outliers"
    elif anomaly_results["anomaly_percentage"] > 5:
        anomaly_results["severity"] = "MEDIUM"
        anomaly_results["recommendation"] = "Review anomalous values for business context"
    else:
        anomaly_results["severity"] = "LOW"
        anomaly_results["recommendation"] = "Anomalies within expected range"

    return anomaly_results


def perform_statistical_tests(df: pd.DataFrame, numeric_cols: List[str],
                              categorical_cols: List[str],
                              target_col: Optional[str] = None) -> Dict[str, Any]:
    """
    Perform statistical tests including normality, group comparisons, and correlation significance.

    Args:
        df: Input DataFrame
        numeric_cols: List of numeric column names
        categorical_cols: List of categorical column names
        target_col: Optional target variable for analysis

    Returns:
        Dictionary with statistical test results
    """
    test_results = {
        "normality_tests": {},
        "group_comparison_tests": [],
        "correlation_significance": {},
        "summary": {}
    }

    try:
        from scipy import stats
    except ImportError:
        test_results["error"] = "scipy not available"
        return test_results

    # 1. Normality tests for numeric columns
    for col in numeric_cols[:10]:  # Limit to first 10 columns
        col_data = df[col].dropna()
        if len(col_data) < 20:  # Need minimum sample size
            continue

        # Shapiro-Wilk test (for n < 5000)
        if len(col_data) <= 5000:
            try:
                sw_stat, sw_p = stats.shapiro(col_data.sample(min(5000, len(col_data))))
                test_results["normality_tests"][col] = {
                    "test": "Shapiro-Wilk",
                    "statistic": round(float(sw_stat), 4),
                    "p_value": round(float(sw_p), 6),
                    "is_normal": bool(sw_p > 0.05),
                    "sample_size": len(col_data)
                }
            except Exception:
                pass

        # D'Agostino-Pearson test (for n >= 20)
        if len(col_data) >= 20:
            try:
                dp_stat, dp_p = stats.normaltest(col_data)
                test_results["normality_tests"][col] = {
                    "test": "D'Agostino-Pearson",
                    "statistic": round(float(dp_stat), 4),
                    "p_value": round(float(dp_p), 6),
                    "is_normal": bool(dp_p > 0.05),
                    "sample_size": len(col_data)
                }
            except Exception:
                pass

    # 2. Group comparison tests (ANOVA/t-test for categorical vs numeric)
    for cat_col in categorical_cols[:5]:  # Limit to first 5 categorical columns
        if df[cat_col].nunique() < 2 or df[cat_col].nunique() > 20:
            continue

        for num_col in numeric_cols[:5]:
            groups = df.groupby(cat_col)[num_col].apply(list)
            valid_groups = [g for g in groups if len(g) >= 5]  # Minimum group size

            if len(valid_groups) >= 2:
                try:
                    if len(valid_groups) == 2:
                        # T-test for 2 groups
                        t_stat, t_p = stats.ttest_ind(valid_groups[0], valid_groups[1], equal_var=False)
                        test_results["group_comparison_tests"].append({
                            "test": "Welch's t-test",
                            "group_column": cat_col,
                            "value_column": num_col,
                            "statistic": round(float(t_stat), 4),
                            "p_value": round(float(t_p), 6),
                            "significant": bool(t_p < 0.05),
                            "groups_compared": 2
                        })
                    else:
                        # ANOVA for 3+ groups
                        f_stat, f_p = stats.f_oneway(*valid_groups)
                        test_results["group_comparison_tests"].append({
                            "test": "ANOVA",
                            "group_column": cat_col,
                            "value_column": num_col,
                            "statistic": round(float(f_stat), 4),
                            "p_value": round(float(f_p), 6),
                            "significant": bool(f_p < 0.05),
                            "groups_compared": len(valid_groups)
                        })
                except Exception:
                    pass

    # 3. Correlation significance tests
    if len(numeric_cols) > 1:
        corr_matrix = df[numeric_cols].corr()
        n = len(df)

        for i, col1 in enumerate(numeric_cols[:10]):
            for col2 in numeric_cols[i+1:10]:
                if col1 in corr_matrix.columns and col2 in corr_matrix.columns:
                    r = corr_matrix.loc[col1, col2]
                    # Calculate p-value for correlation
                    if abs(r) < 1 and n > 2:
                        t_stat = r * np.sqrt((n - 2) / (1 - r**2))
                        p_val = 2 * (1 - stats.t.cdf(abs(t_stat), n - 2))
                        if abs(r) > 0.3:  # Only report meaningful correlations
                            test_results["correlation_significance"][f"{col1}_vs_{col2}"] = {
                                "correlation": round(float(r), 4),
                                "t_statistic": round(float(t_stat), 4),
                                "p_value": round(float(p_val), 6),
                                "significant": bool(p_val < 0.05),
                                "sample_size": n
                            }

    # Summary
    normal_tests = test_results["normality_tests"]
    test_results["summary"] = {
        "normality_tests_performed": len(normal_tests),
        "normal_columns": sum(1 for t in normal_tests.values() if t.get("is_normal", False)),
        "non_normal_columns": sum(1 for t in normal_tests.values() if not t.get("is_normal", True)),
        "group_tests_performed": len(test_results["group_comparison_tests"]),
        "significant_group_differences": sum(1 for t in test_results["group_comparison_tests"] if t.get("significant", False)),
        "correlation_tests_performed": len(test_results["correlation_significance"]),
        "significant_correlations": sum(1 for t in test_results["correlation_significance"].values() if t.get("significant", False))
    }

    return test_results


def assess_business_risks(df: pd.DataFrame, results: Dict[str, Any],
                          kpi_cols: List[str]) -> Dict[str, Any]:
    """
    Assess business risks based on data quality, KPI volatility, and anomalies.

    Args:
        df: Input DataFrame
        results: Dictionary containing analysis results
        kpi_cols: List of KPI column names

    Returns:
        Dictionary with risk assessment scores and details
    """
    risk_assessment = {
        "data_quality_risk": {"score": 0, "factors": []},
        "kpi_volatility_risk": {"score": 0, "factors": []},
        "anomaly_risk": {"score": 0, "factors": []},
        "overall_risk_score": 0,
        "risk_level": "LOW",
        "risk_factors": [],
        "recommendations": []
    }

    # 1. Data Quality Risk (0-100)
    dq = results.get("data_quality", {})
    dq_risk = 0

    missing_pct = dq.get("missing_percentage", 0)
    if missing_pct > 20:
        dq_risk += 40
        risk_assessment["data_quality_risk"]["factors"].append(f"High missing data: {missing_pct:.1f}%")
    elif missing_pct > 10:
        dq_risk += 25
        risk_assessment["data_quality_risk"]["factors"].append(f"Moderate missing data: {missing_pct:.1f}%")
    elif missing_pct > 5:
        dq_risk += 10
        risk_assessment["data_quality_risk"]["factors"].append(f"Low missing data: {missing_pct:.1f}%")

    dup_pct = dq.get("duplicate_percentage", 0)
    if dup_pct > 10:
        dq_risk += 30
        risk_assessment["data_quality_risk"]["factors"].append(f"High duplicate rate: {dup_pct:.1f}%")
    elif dup_pct > 5:
        dq_risk += 15
        risk_assessment["data_quality_risk"]["factors"].append(f"Moderate duplicate rate: {dup_pct:.1f}%")

    risk_assessment["data_quality_risk"]["score"] = min(100, dq_risk)

    # 2. KPI Volatility Risk (0-100)
    kpi_summary = results.get("kpi_summary", {})
    kpi_risk = 0

    for kpi, stats in kpi_summary.items():
        cv = stats.get("coefficient_of_variation")
        if cv is not None:
            if cv > 1.0:  # CV > 100%
                kpi_risk += 25
                risk_assessment["kpi_volatility_risk"]["factors"].append(f"Extreme volatility in {kpi} (CV={cv:.2f})")
            elif cv > 0.5:  # CV > 50%
                kpi_risk += 15
                risk_assessment["kpi_volatility_risk"]["factors"].append(f"High volatility in {kpi} (CV={cv:.2f})")
            elif cv > 0.3:  # CV > 30%
                kpi_risk += 5
                risk_assessment["kpi_volatility_risk"]["factors"].append(f"Moderate volatility in {kpi} (CV={cv:.2f})")

    # Cap KPI risk
    risk_assessment["kpi_volatility_risk"]["score"] = min(100, kpi_risk)

    # 3. Anomaly Risk (0-100)
    anomalies = results.get("anomaly_detection", {})
    anomaly_risk = 0

    anomaly_pct = anomalies.get("anomaly_percentage", 0)
    if anomaly_pct > 10:
        anomaly_risk += 50
        risk_assessment["anomaly_risk"]["factors"].append(f"High anomaly rate: {anomaly_pct:.1f}%")
    elif anomaly_pct > 5:
        anomaly_risk += 30
        risk_assessment["anomaly_risk"]["factors"].append(f"Moderate anomaly rate: {anomaly_pct:.1f}%")
    elif anomaly_pct > 2:
        anomaly_risk += 10
        risk_assessment["anomaly_risk"]["factors"].append(f"Low anomaly rate: {anomaly_pct:.1f}%")

    risk_assessment["anomaly_risk"]["score"] = min(100, anomaly_risk)

    # 4. Calculate Overall Risk Score
    overall_risk = (
        risk_assessment["data_quality_risk"]["score"] * 0.3 +
        risk_assessment["kpi_volatility_risk"]["score"] * 0.4 +
        risk_assessment["anomaly_risk"]["score"] * 0.3
    )
    risk_assessment["overall_risk_score"] = round(overall_risk, 1)

    # 5. Determine Risk Level
    if overall_risk >= 70:
        risk_assessment["risk_level"] = "CRITICAL"
        risk_assessment["recommendations"].append("Immediate attention required: Address data quality and investigate anomalies")
    elif overall_risk >= 50:
        risk_assessment["risk_level"] = "HIGH"
        risk_assessment["recommendations"].append("Priority action needed: Review KPI volatility and data completeness")
    elif overall_risk >= 30:
        risk_assessment["risk_level"] = "MEDIUM"
        risk_assessment["recommendations"].append("Monitor closely: Schedule regular data quality reviews")
    else:
        risk_assessment["risk_level"] = "LOW"
        risk_assessment["recommendations"].append("Continue standard monitoring procedures")

    # 6. Compile all risk factors
    risk_assessment["risk_factors"] = (
        risk_assessment["data_quality_risk"]["factors"] +
        risk_assessment["kpi_volatility_risk"]["factors"] +
        risk_assessment["anomaly_risk"]["factors"]
    )

    return risk_assessment


def identify_opportunities(df: pd.DataFrame, results: Dict[str, Any],
                           kpi_cols: List[str]) -> Dict[str, Any]:
    """
    Identify business opportunities from segment analysis and correlations.

    Args:
        df: Input DataFrame
        results: Dictionary containing analysis results
        kpi_cols: List of KPI column names

    Returns:
        Dictionary with identified opportunities
    """
    opportunities = {
        "high_potential_segments": [],
        "underperforming_segments": [],
        "correlation_opportunities": [],
        "kpi_improvement_opportunities": [],
        "growth_opportunities": [],
        "summary": {}
    }

    # 1. Segment-based opportunities
    seg_analysis = results.get("segment_analysis", {})
    for segment_col, seg_data in seg_analysis.items():
        for metric, data in seg_data.items():
            if metric in kpi_cols or any(kw in metric.lower() for kw in ['revenue', 'sales', 'profit', 'performance']):
                top_performers = data.get("top_performers", [])
                bottom_performers = data.get("bottom_performers", [])

                # High potential segments (top performers)
                for performer in top_performers[:2]:
                    opportunities["high_potential_segments"].append({
                        "segment_type": segment_col,
                        "segment_value": str(performer),
                        "metric": metric,
                        "opportunity": f"Study and replicate success factors from {segment_col}={performer}",
                        "priority": "HIGH"
                    })

                # Underperforming segments (improvement opportunities)
                for performer in bottom_performers[:2]:
                    opportunities["underperforming_segments"].append({
                        "segment_type": segment_col,
                        "segment_value": str(performer),
                        "metric": metric,
                        "opportunity": f"Investigate and address underperformance in {segment_col}={performer}",
                        "priority": "MEDIUM"
                    })

    # 2. Correlation-based opportunities
    correlations = results.get("correlations", {})
    high_corr = correlations.get("high_correlations", [])

    for corr in high_corr[:5]:
        if corr["relationship"] == "positive" and corr["strength"] in ["very_strong", "strong"]:
            opportunities["correlation_opportunities"].append({
                "feature1": corr["feature1"],
                "feature2": corr["feature2"],
                "correlation": corr["correlation"],
                "opportunity": f"Leverage relationship between {corr['feature1']} and {corr['feature2']} for optimization",
                "action": f"Increase {corr['feature1']} to potentially improve {corr['feature2']}"
            })

    # 3. KPI improvement opportunities
    kpi_summary = results.get("kpi_summary", {})
    for kpi, stats in kpi_summary.items():
        # Identify KPIs with high variance (opportunity for stabilization)
        cv = stats.get("coefficient_of_variation")
        if cv and cv > 0.5:
            opportunities["kpi_improvement_opportunities"].append({
                "kpi": kpi,
                "current_cv": cv,
                "opportunity": f"Reduce variability in {kpi} to improve predictability",
                "target_cv": 0.3,
                "potential_impact": "HIGH" if cv > 1.0 else "MEDIUM"
            })

        # Identify KPIs with negative values (if applicable)
        negative_pct = stats.get("negative_values_pct", 0)
        if negative_pct > 10:
            opportunities["kpi_improvement_opportunities"].append({
                "kpi": kpi,
                "negative_percentage": negative_pct,
                "opportunity": f"Address negative values in {kpi} ({negative_pct:.1f}% of records)",
                "potential_impact": "HIGH"
            })

    # 4. Growth opportunities from trends
    trends = results.get("trend_analysis", {})
    if trends.get("trends_detected"):
        for trend in trends.get("trends_detected", [])[:3]:
            if trend.get("direction") == "increasing":
                opportunities["growth_opportunities"].append({
                    "metric": trend.get("column"),
                    "trend": "increasing",
                    "opportunity": f"Capitalize on upward trend in {trend.get('column')}",
                    "rate": trend.get("rate_of_change")
                })

    # Summary
    opportunities["summary"] = {
        "total_opportunities": (
            len(opportunities["high_potential_segments"]) +
            len(opportunities["underperforming_segments"]) +
            len(opportunities["correlation_opportunities"]) +
            len(opportunities["kpi_improvement_opportunities"]) +
            len(opportunities["growth_opportunities"])
        ),
        "high_priority_count": sum(1 for o in opportunities["high_potential_segments"] if o.get("priority") == "HIGH"),
        "potential_revenue_impact": "HIGH" if len(opportunities["high_potential_segments"]) > 3 else "MEDIUM"
    }

    return opportunities


def create_benchmarks(df: pd.DataFrame, numeric_cols: List[str],
                      kpi_cols: List[str]) -> Dict[str, Any]:
    """
    Create statistical benchmarks and control chart thresholds.

    Args:
        df: Input DataFrame
        numeric_cols: List of numeric column names
        kpi_cols: List of KPI column names

    Returns:
        Dictionary with benchmark statistics and thresholds
    """
    benchmarks = {
        "kpi_benchmarks": {},
        "numeric_benchmarks": {},
        "control_chart_thresholds": {},
        "performance_tiers": {},
        "summary": {}
    }

    # 1. KPI Benchmarks
    for col in kpi_cols:
        if col not in df.columns:
            continue

        col_data = df[col].dropna()
        if len(col_data) < 10:
            continue

        mean_val = col_data.mean()
        std_val = col_data.std()

        benchmarks["kpi_benchmarks"][col] = {
            "mean": round(float(mean_val), 4),
            "median": round(float(col_data.median()), 4),
            "std": round(float(std_val), 4),
            "min": round(float(col_data.min()), 4),
            "max": round(float(col_data.max()), 4),
            "p10": round(float(col_data.quantile(0.10)), 4),
            "p25": round(float(col_data.quantile(0.25)), 4),
            "p50": round(float(col_data.quantile(0.50)), 4),
            "p75": round(float(col_data.quantile(0.75)), 4),
            "p90": round(float(col_data.quantile(0.90)), 4),
            "benchmark_target": round(float(mean_val), 4),  # Mean as target
            "stretch_goal": round(float(mean_val + std_val), 4),  # Mean + 1 std
            "minimum_acceptable": round(float(mean_val - std_val), 4)  # Mean - 1 std
        }

    # 2. Numeric Column Benchmarks
    for col in numeric_cols:
        if col in kpi_cols:  # Skip if already processed as KPI
            continue

        col_data = df[col].dropna()
        if len(col_data) < 10:
            continue

        benchmarks["numeric_benchmarks"][col] = {
            "mean": round(float(col_data.mean()), 4),
            "median": round(float(col_data.median()), 4),
            "std": round(float(col_data.std()), 4),
            "p25": round(float(col_data.quantile(0.25)), 4),
            "p50": round(float(col_data.quantile(0.50)), 4),
            "p75": round(float(col_data.quantile(0.75)), 4)
        }

    # 3. Control Chart Thresholds (for KPIs)
    for col in kpi_cols:
        if col not in df.columns:
            continue

        col_data = df[col].dropna()
        if len(col_data) < 10:
            continue

        mean_val = col_data.mean()
        std_val = col_data.std()

        benchmarks["control_chart_thresholds"][col] = {
            "center_line": round(float(mean_val), 4),
            "ucl": round(float(mean_val + 3 * std_val), 4),  # Upper Control Limit
            "lcl": round(float(mean_val - 3 * std_val), 4),  # Lower Control Limit
            "uwl": round(float(mean_val + 2 * std_val), 4),  # Upper Warning Limit
            "lwl": round(float(mean_val - 2 * std_val), 4),  # Lower Warning Limit
            "uzl": round(float(mean_val + 1 * std_val), 4),  # Upper Zone Limit
            "lzl": round(float(mean_val - 1 * std_val), 4),  # Lower Zone Limit
            "std": round(float(std_val), 4)
        }

    # 4. Performance Tiers
    for col in kpi_cols:
        if col not in df.columns:
            continue

        col_data = df[col].dropna()
        if len(col_data) < 10:
            continue

        p25 = col_data.quantile(0.25)
        p50 = col_data.quantile(0.50)
        p75 = col_data.quantile(0.75)

        benchmarks["performance_tiers"][col] = {
            "excellent_threshold": round(float(p75), 4),
            "good_threshold": round(float(p50), 4),
            "needs_improvement_threshold": round(float(p25), 4),
            "tiers": {
                "excellent": f">= {p75:.2f}",
                "good": f"{p50:.2f} - {p75:.2f}",
                "average": f"{p25:.2f} - {p50:.2f}",
                "needs_improvement": f"< {p25:.2f}"
            }
        }

    # Summary
    benchmarks["summary"] = {
        "kpi_benchmarks_created": len(benchmarks["kpi_benchmarks"]),
        "numeric_benchmarks_created": len(benchmarks["numeric_benchmarks"]),
        "control_charts_created": len(benchmarks["control_chart_thresholds"]),
        "performance_tiers_created": len(benchmarks["performance_tiers"])
    }

    return benchmarks


def analyze_trends(df: pd.DataFrame, numeric_cols: List[str],
                   datetime_cols: List[str]) -> Dict[str, Any]:
    """
    Analyze temporal and sequential trends in the data.

    Args:
        df: Input DataFrame
        numeric_cols: List of numeric column names
        datetime_cols: List of datetime column names

    Returns:
        Dictionary with trend analysis results
    """
    trend_analysis = {
        "temporal_trends": {},
        "sequential_trends": {},
        "trends_detected": [],
        "seasonality_indicators": {},
        "summary": {}
    }

    # 1. Temporal trends (if datetime columns exist)
    if datetime_cols and len(datetime_cols) > 0:
        date_col = datetime_cols[0]
        try:
            df_sorted = df.sort_values(date_col).reset_index(drop=True)

            for col in numeric_cols[:5]:  # Limit to first 5 numeric columns
                col_data = df_sorted[col].dropna()
                if len(col_data) < 10:
                    continue

                # Calculate trend using linear regression approximation
                x = np.arange(len(col_data))
                if len(x) > 1:
                    # Simple linear trend
                    slope = np.polyfit(x, col_data, 1)[0]

                    # Calculate trend direction and strength
                    mean_val = col_data.mean()
                    if mean_val != 0:
                        relative_slope = slope / abs(mean_val)
                    else:
                        relative_slope = 0

                    # Determine trend direction
                    if abs(relative_slope) > 0.01:
                        direction = "increasing" if slope > 0 else "decreasing"
                        strength = "strong" if abs(relative_slope) > 0.05 else "moderate"

                        trend_analysis["temporal_trends"][col] = {
                            "direction": direction,
                            "slope": round(float(slope), 6),
                            "relative_slope": round(float(relative_slope), 6),
                            "strength": strength,
                            "start_value": round(float(col_data.iloc[0]), 4),
                            "end_value": round(float(col_data.iloc[-1]), 4),
                            "change_percentage": round(float((col_data.iloc[-1] - col_data.iloc[0]) / abs(col_data.iloc[0]) * 100), 2) if col_data.iloc[0] != 0 else 0
                        }

                        trend_analysis["trends_detected"].append({
                            "column": col,
                            "type": "temporal",
                            "direction": direction,
                            "strength": strength,
                            "rate_of_change": round(float(relative_slope * 100), 2)
                        })
        except Exception:
            pass

    # 2. Sequential trends (row-order based)
    for col in numeric_cols[:5]:
        col_data = df[col].dropna()
        if len(col_data) < 10:
            continue

        # Calculate moving averages
        window = min(5, len(col_data) // 3)
        if window >= 2:
            ma = col_data.rolling(window=window).mean().dropna()

            # Trend in moving average
            if len(ma) > 1:
                ma_trend = ma.iloc[-1] - ma.iloc[0]
                direction = "increasing" if ma_trend > 0 else "decreasing"

                trend_analysis["sequential_trends"][col] = {
                    "moving_average_window": window,
                    "ma_start": round(float(ma.iloc[0]), 4),
                    "ma_end": round(float(ma.iloc[-1]), 4),
                    "ma_change": round(float(ma_trend), 4),
                    "direction": direction
                }

        # Calculate period-over-period changes
        if len(col_data) > 1:
            pct_change = col_data.pct_change().dropna()
            trend_analysis["sequential_trends"].setdefault(col, {})
            trend_analysis["sequential_trends"][col].update({
                "avg_period_change": round(float(pct_change.mean()), 4),
                "max_period_increase": round(float(pct_change.max()), 4),
                "max_period_decrease": round(float(pct_change.min()), 4),
                "volatility": round(float(pct_change.std()), 4)
            })

    # 3. Seasonality indicators (simplified)
    for col in numeric_cols[:3]:
        col_data = df[col].dropna()
        if len(col_data) >= 24:  # Need enough data for seasonality
            # Check for periodic patterns using autocorrelation approximation
            autocorr_lag_1 = col_data.autocorr(lag=1) if len(col_data) > 1 else 0
            autocorr_lag_7 = col_data.autocorr(lag=7) if len(col_data) > 7 else 0
            autocorr_lag_12 = col_data.autocorr(lag=12) if len(col_data) > 12 else 0

            trend_analysis["seasonality_indicators"][col] = {
                "autocorr_lag_1": round(float(autocorr_lag_1), 4),
                "autocorr_lag_7": round(float(autocorr_lag_7), 4),
                "autocorr_lag_12": round(float(autocorr_lag_12), 4),
                "potential_seasonality": bool(abs(autocorr_lag_7) > 0.3 or abs(autocorr_lag_12) > 0.3)
            }

    # Summary
    trend_analysis["summary"] = {
        "temporal_trends_analyzed": len(trend_analysis["temporal_trends"]),
        "sequential_trends_analyzed": len(trend_analysis["sequential_trends"]),
        "trends_detected_count": len(trend_analysis["trends_detected"]),
        "increasing_trends": sum(1 for t in trend_analysis["trends_detected"] if t.get("direction") == "increasing"),
        "decreasing_trends": sum(1 for t in trend_analysis["trends_detected"] if t.get("direction") == "decreasing")
    }

    return trend_analysis


def analyze_value_distributions(df: pd.DataFrame, numeric_cols: List[str],
                                categorical_cols: List[str]) -> Dict[str, Any]:
    """
    Analyze distribution families for numeric and categorical columns.

    Args:
        df: Input DataFrame
        numeric_cols: List of numeric column names
        categorical_cols: List of categorical column names

    Returns:
        Dictionary with distribution analysis results
    """
    distribution_analysis = {
        "numeric_distributions": {},
        "categorical_distributions": {},
        "distribution_summary": {},
        "recommendations": []
    }

    # 1. Numeric Distribution Analysis
    for col in numeric_cols:
        col_data = df[col].dropna()
        if len(col_data) < 10:
            continue

        # Calculate distribution characteristics
        mean_val = col_data.mean()
        median_val = col_data.median()
        std_val = col_data.std()
        skewness = col_data.skew()
        kurtosis = col_data.kurtosis()

        # Determine likely distribution family
        distribution_family = "unknown"
        confidence = 0.0

        # Normal distribution check
        if abs(skewness) < 0.5 and -0.5 < kurtosis < 0.5:
            distribution_family = "normal"
            confidence = 0.8
        elif skewness > 2:
            distribution_family = "log_normal" if (col_data > 0).all() else "exponential"
            confidence = 0.7
        elif skewness < -2:
            distribution_family = "left_skewed"
            confidence = 0.7
        elif kurtosis > 3:
            distribution_family = "heavy_tailed"
            confidence = 0.6
        elif kurtosis < -1:
            distribution_family = "light_tailed"
            confidence = 0.6
        elif abs(skewness) < 1:
            distribution_family = "approximately_normal"
            confidence = 0.5

        # Percentile analysis
        percentiles = col_data.quantile([0.01, 0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95, 0.99])

        distribution_analysis["numeric_distributions"][col] = {
            "distribution_family": distribution_family,
            "confidence": confidence,
            "mean": round(float(mean_val), 4),
            "median": round(float(median_val), 4),
            "std": round(float(std_val), 4),
            "skewness": round(float(skewness), 4),
            "kurtosis": round(float(kurtosis), 4),
            "percentiles": {str(k): round(float(v), 4) for k, v in percentiles.items()},
            "iqr": round(float(col_data.quantile(0.75) - col_data.quantile(0.25)), 4),
            "range": round(float(col_data.max() - col_data.min()), 4),
            "outlier_bounds": {
                "lower": round(float(col_data.quantile(0.25) - 1.5 * (col_data.quantile(0.75) - col_data.quantile(0.25))), 4),
                "upper": round(float(col_data.quantile(0.75) + 1.5 * (col_data.quantile(0.75) - col_data.quantile(0.25))), 4)
            }
        }

        # Add recommendations
        if distribution_family in ["log_normal", "exponential"]:
            distribution_analysis["recommendations"].append(
                f"Consider log transformation for '{col}' to normalize distribution"
            )
        if abs(skewness) > 2:
            distribution_analysis["recommendations"].append(
                f"'{col}' has extreme skewness ({skewness:.2f}); consider transformation or robust statistics"
            )

    # 2. Categorical Distribution Analysis
    for col in categorical_cols:
        col_data = df[col].dropna()
        if len(col_data) < 5:
            continue

        value_counts = col_data.value_counts()
        n_categories = len(value_counts)

        # Calculate entropy (measure of distribution uniformity)
        probs = value_counts / len(col_data)
        entropy = -np.sum(probs * np.log2(probs + 1e-10))
        max_entropy = np.log2(n_categories) if n_categories > 1 else 0
        normalized_entropy = entropy / max_entropy if max_entropy > 0 else 0

        # Determine distribution pattern
        if n_categories == 1:
            pattern = "constant"
        elif normalized_entropy > 0.9:
            pattern = "uniform"
        elif probs.iloc[0] > 0.8:
            pattern = "highly_concentrated"
        elif probs.iloc[0] > 0.5:
            pattern = "concentrated"
        elif probs.iloc[0] > 0.3:
            pattern = "moderately_concentrated"
        else:
            pattern = "diverse"

        distribution_analysis["categorical_distributions"][col] = {
            "pattern": pattern,
            "n_categories": n_categories,
            "entropy": round(float(entropy), 4),
            "normalized_entropy": round(float(normalized_entropy), 4),
            "top_category": str(value_counts.index[0]),
            "top_category_frequency": int(value_counts.iloc[0]),
            "top_category_percentage": round(float(probs.iloc[0] * 100), 2),
            "value_distribution": value_counts.head(20).to_dict()
        }

    # 3. Distribution Summary
    numeric_families = [d["distribution_family"] for d in distribution_analysis["numeric_distributions"].values()]
    distribution_analysis["distribution_summary"] = {
        "numeric_columns_analyzed": len(distribution_analysis["numeric_distributions"]),
        "categorical_columns_analyzed": len(distribution_analysis["categorical_distributions"]),
        "distribution_families_found": dict(pd.Series(numeric_families).value_counts()) if numeric_families else {},
        "normal_distribution_count": sum(1 for f in numeric_families if f in ["normal", "approximately_normal"]),
        "skewed_distribution_count": sum(1 for f in numeric_families if "skewed" in f or f in ["log_normal", "exponential"])
    }

    return distribution_analysis


def generate_actionable_recommendations(df: pd.DataFrame, results: Dict[str, Any],
                                        kpi_cols: List[str]) -> List[Dict[str, Any]]:
    """
    Generate prioritized, actionable recommendations with priority, effort, timeline, stakeholders, and ROI.

    Args:
        df: Input DataFrame
        results: Dictionary containing analysis results
        kpi_cols: List of KPI column names

    Returns:
        List of recommendation dictionaries
    """
    recommendations = []

    # 1. Data Quality Recommendations
    dq = results.get("data_quality", {})
    if dq.get("missing_percentage", 0) > 5:
        recommendations.append({
            "id": "DQ001",
            "category": "Data Quality",
            "title": "Address Missing Data",
            "description": f"Dataset has {dq['missing_percentage']:.1f}% missing values. Implement data imputation or collection improvements.",
            "priority": "HIGH" if dq["missing_percentage"] > 15 else "MEDIUM",
            "effort": "MEDIUM",
            "timeline": "2-4 weeks",
            "stakeholders": ["Data Engineering", "Data Governance"],
            "expected_roi": "Improved model accuracy and decision reliability",
            "action_items": [
                "Identify root cause of missing data",
                "Implement data validation at source",
                "Apply appropriate imputation strategies"
            ]
        })

    if dq.get("duplicate_percentage", 0) > 2:
        recommendations.append({
            "id": "DQ002",
            "category": "Data Quality",
            "title": "Eliminate Duplicate Records",
            "description": f"Found {dq['duplicate_percentage']:.1f}% duplicate records. Implement deduplication processes.",
            "priority": "MEDIUM",
            "effort": "LOW",
            "timeline": "1-2 weeks",
            "stakeholders": ["Data Engineering", "IT Operations"],
            "expected_roi": "Accurate aggregations and reduced storage costs",
            "action_items": [
                "Identify duplicate detection rules",
                "Implement automated deduplication",
                "Add unique constraints at database level"
            ]
        })

    # 2. KPI Optimization Recommendations
    kpi_summary = results.get("kpi_summary", {})
    for kpi, stats in list(kpi_summary.items())[:3]:
        cv = stats.get("coefficient_of_variation")
        if cv and cv > 0.5:
            recommendations.append({
                "id": f"KPI001_{kpi[:5]}",
                "category": "KPI Optimization",
                "title": f"Stabilize {kpi.replace('_', ' ').title()}",
                "description": f"High variability detected (CV={cv:.2f}). Investigate causes and implement stabilization measures.",
                "priority": "HIGH" if cv > 1.0 else "MEDIUM",
                "effort": "HIGH",
                "timeline": "4-8 weeks",
                "stakeholders": ["Business Operations", "Analytics", "Process Owners"],
                "expected_roi": "Improved predictability and planning accuracy",
                "action_items": [
                    f"Analyze drivers of {kpi} variability",
                    "Identify and address root causes",
                    "Implement monitoring and alerting"
                ]
            })

    # 3. Segment-Based Recommendations
    seg_analysis = results.get("segment_analysis", {})
    for segment_col, seg_data in list(seg_analysis.items())[:2]:
        for metric, data in list(seg_data.items())[:1]:
            if metric in kpi_cols:
                top = data.get("top_performers", [])
                bottom = data.get("bottom_performers", [])
                if top and bottom:
                    recommendations.append({
                        "id": f"SEG001_{segment_col[:5]}",
                        "category": "Segment Optimization",
                        "title": f"Leverage {segment_col.replace('_', ' ').title()} Performance Differences",
                        "description": f"Significant performance variation across {segment_col}. Top performers: {top[:2]}. Bottom performers: {bottom[:2]}.",
                        "priority": "HIGH",
                        "effort": "MEDIUM",
                        "timeline": "4-6 weeks",
                        "stakeholders": ["Business Units", "Strategy", "Operations"],
                        "expected_roi": "Potential 10-20% improvement through best practice sharing",
                        "action_items": [
                            f"Conduct deep-dive analysis of top-performing {segment_col}",
                            "Document and codify success factors",
                            "Create improvement plans for underperformers"
                        ]
                    })

    # 4. Correlation-Based Recommendations
    correlations = results.get("correlations", {})
    high_corr = correlations.get("high_correlations", [])
    for corr in high_corr[:2]:
        if corr["relationship"] == "positive" and corr["strength"] in ["very_strong", "strong"]:
            recommendations.append({
                "id": f"COR001_{corr['feature1'][:5]}",
                "category": "Leverage Correlations",
                "title": f"Optimize {corr['feature1'].replace('_', ' ').title()}",
                "description": f"Strong correlation ({corr['correlation']:.2f}) with {corr['feature2']}. Improving {corr['feature1']} may drive {corr['feature2']}.",
                "priority": "MEDIUM",
                "effort": "MEDIUM",
                "timeline": "4-8 weeks",
                "stakeholders": ["Business Operations", "Strategy"],
                "expected_roi": "Compound improvement across correlated metrics",
                "action_items": [
                    f"Validate causal relationship between {corr['feature1']} and {corr['feature2']}",
                    "Design interventions to improve leading indicator",
                    "Monitor impact on correlated metrics"
                ]
            })

    # 5. Risk Mitigation Recommendations
    risk = results.get("risk_assessment", {})
    if risk.get("overall_risk_score", 0) > 40:
        recommendations.append({
            "id": "RISK001",
            "category": "Risk Mitigation",
            "title": "Address Identified Business Risks",
            "description": f"Overall risk score: {risk['overall_risk_score']}/100 ({risk.get('risk_level', 'UNKNOWN')}). {len(risk.get('risk_factors', []))} risk factors identified.",
            "priority": "HIGH" if risk["overall_risk_score"] > 60 else "MEDIUM",
            "effort": "HIGH",
            "timeline": "Ongoing",
            "stakeholders": ["Risk Management", "Executive Leadership", "All Departments"],
            "expected_roi": "Reduced business disruption and improved resilience",
            "action_items": [
                "Review all identified risk factors",
                "Develop mitigation strategies for each risk",
                "Implement monitoring and early warning systems"
            ]
        })

    # 6. Opportunity Pursuit Recommendations
    opportunities = results.get("opportunity_analysis", {})
    if opportunities.get("high_potential_segments"):
        recommendations.append({
            "id": "OPP001",
            "category": "Growth Opportunity",
            "title": "Capitalize on High-Potential Segments",
            "description": f"{len(opportunities['high_potential_segments'])} high-potential segments identified for focused investment.",
            "priority": "HIGH",
            "effort": "MEDIUM",
            "timeline": "4-12 weeks",
            "stakeholders": ["Strategy", "Business Development", "Marketing"],
            "expected_roi": "Potential 15-30% growth in targeted segments",
            "action_items": [
                "Prioritize segments by potential and feasibility",
                "Develop segment-specific strategies",
                "Allocate resources for targeted initiatives"
            ]
        })

    # Sort recommendations by priority
    priority_order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    recommendations.sort(key=lambda x: priority_order.get(x["priority"], 3))

    return recommendations


def create_executive_summary(df: pd.DataFrame, results: Dict[str, Any],
                             kpi_cols: List[str]) -> Dict[str, Any]:
    """
    Create an executive one-pager with key metrics, health score, top findings, and critical actions.

    Args:
        df: Input DataFrame
        results: Dictionary containing analysis results
        kpi_cols: List of KPI column names

    Returns:
        Dictionary with executive summary
    """
    executive_summary = {
        "report_title": "Business Intelligence Analysis Report",
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "data_overview": {},
        "health_score": {},
        "key_metrics": {},
        "top_findings": [],
        "critical_actions": [],
        "risk_snapshot": {},
        "opportunity_snapshot": {},
        "next_steps": []
    }

    # 1. Data Overview
    dq = results.get("data_quality", {})
    executive_summary["data_overview"] = {
        "total_records": f"{len(df):,}",
        "total_features": len(df.columns),
        "data_quality_score": dq.get("overall_quality_score", 0),
        "completeness": f"{100 - dq.get('missing_percentage', 0):.1f}%",
        "analysis_date": datetime.now().strftime("%Y-%m-%d")
    }

    # 2. Overall Health Score (0-100)
    quality_score = dq.get("overall_quality_score", 50)
    risk_score = results.get("risk_assessment", {}).get("overall_risk_score", 50)
    health_score = max(0, min(100, quality_score - (risk_score * 0.3)))

    executive_summary["health_score"] = {
        "overall": round(health_score, 1),
        "rating": "EXCELLENT" if health_score >= 80 else "GOOD" if health_score >= 60 else "FAIR" if health_score >= 40 else "POOR",
        "components": {
            "data_quality": quality_score,
            "risk_adjusted": round(health_score, 1)
        }
    }

    # 3. Key Metrics (KPI Summary)
    kpi_summary = results.get("kpi_summary", {})
    for kpi in kpi_cols[:5]:
        if kpi in kpi_summary:
            stats = kpi_summary[kpi]
            executive_summary["key_metrics"][kpi] = {
                "value": stats.get("mean", 0),
                "total": stats.get("total", 0),
                "trend": "stable",  # Would need historical data for actual trend
                "status": "ON_TRACK"  # Would need targets for actual status
            }

    # 4. Top Findings (Top 5)
    findings = []

    # Add insights as findings
    business_insights = results.get("business_insights", [])
    for insight in business_insights[:3]:
        findings.append({
            "type": "INSIGHT",
            "description": insight
        })

    # Add correlation findings
    high_corr = results.get("correlations", {}).get("high_correlations", [])
    if high_corr:
        findings.append({
            "type": "CORRELATION",
            "description": f"Strong relationship: {high_corr[0]['feature1']} and {high_corr[0]['feature2']} (r={high_corr[0]['correlation']:.2f})"
        })

    # Add segment findings
    seg_analysis = results.get("segment_analysis", {})
    for segment_col, seg_data in list(seg_analysis.items())[:1]:
        for metric, data in list(seg_data.items())[:1]:
            if data.get("variance_explained", 0) > 0.3:
                findings.append({
                    "type": "SEGMENT",
                    "description": f"{segment_col} drives {data['variance_explained']*100:.0f}% of {metric} variation"
                })

    executive_summary["top_findings"] = findings[:5]

    # 5. Critical Actions (Top 3)
    recommendations = results.get("actionable_recommendations", [])
    for rec in recommendations[:3]:
        executive_summary["critical_actions"].append({
            "action": rec["title"],
            "priority": rec["priority"],
            "timeline": rec["timeline"],
            "owner": rec["stakeholders"][0] if rec["stakeholders"] else "TBD"
        })

    # 6. Risk Snapshot
    risk = results.get("risk_assessment", {})
    executive_summary["risk_snapshot"] = {
        "overall_risk_score": risk.get("overall_risk_score", 0),
        "risk_level": risk.get("risk_level", "UNKNOWN"),
        "key_risks": risk.get("risk_factors", [])[:3]
    }

    # 7. Opportunity Snapshot
    opportunities = results.get("opportunity_analysis", {})
    executive_summary["opportunity_snapshot"] = {
        "total_opportunities": opportunities.get("summary", {}).get("total_opportunities", 0),
        "high_potential_segments": len(opportunities.get("high_potential_segments", [])),
        "top_opportunity": opportunities.get("high_potential_segments", [{}])[0].get("opportunity", "None identified") if opportunities.get("high_potential_segments") else "None identified"
    }

    # 8. Next Steps
    executive_summary["next_steps"] = [
        "Review detailed analysis findings with stakeholders",
        "Prioritize critical actions based on business impact",
        "Schedule follow-up analysis to track improvements",
        "Integrate insights into strategic planning process"
    ]

    return executive_summary
