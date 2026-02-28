"""
Author: Abdalrhman Morida
Email: abdalrhman30x@gmail.com
GitHub: https://github.com/Abdalrhman10x
------
Visualization utilities - Generic for any dataset.
"""
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from typing import List, Optional, Dict, Any


def generate_plots(
    df: pd.DataFrame, 
    output_dir: Path,
    config: Optional[Dict[str, Any]] = None
) -> List[Path]:
    """
    Generate standard exploratory plots for a DataFrame.
    
    Args:
        df: Input DataFrame
        output_dir: Directory to save plots
        config: Configuration dictionary
        
    Returns:
        List of saved plot file paths
    """
    # Load config or use defaults
    if config is None:
        config = {}
    
    viz_config = config.get("visualization", {})
    
    # Style
    style = viz_config.get("style", "whitegrid")
    sns.set_style(style)
    
    # Figure settings
    figure_config = viz_config.get("figure", {})
    dpi = figure_config.get("dpi", 150)
    figsize = (figure_config.get("figsize_width", 10), figure_config.get("figsize_height", 6))
    
    # Plot limits
    max_numeric = viz_config.get("max_numeric_plots", 5)
    max_categorical = viz_config.get("max_categorical_plots", 5)
    
    # Which plots to enable
    plots_config = viz_config.get("plots", {})

    # Create output directory
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    saved_plots = []
    
    numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns.tolist()
    categorical_cols = df.select_dtypes(include=['object', 'category', 'bool']).columns.tolist()

    # 1. Distribution plots for numeric columns
    if plots_config.get("distribution", True):
        for col in numeric_cols[:max_numeric]:
            fig, ax = plt.subplots(figsize=figsize)
            sns.histplot(df[col].dropna(), kde=True, ax=ax)
            ax.set_title(f'Distribution of {col}')
            ax.set_xlabel(col)
            ax.set_ylabel('Frequency')
            plot_path = output_dir / f'dist_{col}.png'
            plt.savefig(plot_path, dpi=dpi, bbox_inches='tight')
            plt.close(fig)
            saved_plots.append(plot_path)

    # 2. Correlation heatmap
    if plots_config.get("correlation_heatmap", True) and len(numeric_cols) > 1:
        fig, ax = plt.subplots(figsize=(10, 8))
        corr_matrix = df[numeric_cols].corr()
        cmap = viz_config.get("colors", {}).get("heatmap_cmap", "coolwarm")
        sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap=cmap, center=0, ax=ax)
        ax.set_title('Correlation Heatmap')
        plot_path = output_dir / 'correlation_heatmap.png'
        plt.savefig(plot_path, dpi=dpi, bbox_inches='tight')
        plt.close(fig)
        saved_plots.append(plot_path)

    # 3. Box plots for numeric columns
    if plots_config.get("boxplot", True):
        for col in numeric_cols[:max_numeric]:
            fig, ax = plt.subplots(figsize=figsize)
            sns.boxplot(y=df[col].dropna(), ax=ax)
            ax.set_title(f'Box Plot of {col}')
            ax.set_ylabel(col)
            plot_path = output_dir / f'box_{col}.png'
            plt.savefig(plot_path, dpi=dpi, bbox_inches='tight')
            plt.close(fig)
            saved_plots.append(plot_path)

    # 4. Count plots for categorical columns
    if plots_config.get("countplot", True):
        for col in categorical_cols[:max_categorical]:
            if df[col].nunique() <= 15:
                fig, ax = plt.subplots(figsize=figsize)
                sns.countplot(y=df[col], order=df[col].value_counts().index[:10], ax=ax)
                ax.set_title(f'Count of {col}')
                ax.set_xlabel('Count')
                plot_path = output_dir / f'count_{col}.png'
                plt.savefig(plot_path, dpi=dpi, bbox_inches='tight')
                plt.close(fig)
                saved_plots.append(plot_path)

    # 5. Summary statistics table
    if plots_config.get("summary_table", True):
        fig, ax = plt.subplots(figsize=(10, 4))
        summary = df.describe().round(2)
        ax.axis('tight')
        ax.axis('off')
        table = ax.table(cellText=summary.values, colLabels=summary.columns, 
                         rowLabels=summary.index, loc='center', cellLoc='center')
        table.auto_set_font_size(False)
        table.set_fontsize(9)
        ax.set_title('Summary Statistics', pad=20)
        plot_path = output_dir / 'summary_stats.png'
        plt.savefig(plot_path, dpi=dpi, bbox_inches='tight')
        plt.close(fig)
        saved_plots.append(plot_path)

    return saved_plots


def plot_time_series(
    df: pd.DataFrame,
    date_col: str,
    value_col: str,
    output_path: Path,
    agg: str = 'mean'
) -> Path:
    """
    Plot time series data.
    
    Args:
        df: Input DataFrame
        date_col: Date column name
        value_col: Value column to plot
        output_path: Output file path
        agg: Aggregation function ('mean', 'sum', 'count')
        
    Returns:
        Path to saved plot
    """
    df = df.copy()
    df[date_col] = pd.to_datetime(df[date_col])
    
    # Aggregate by date
    aggregated = df.groupby(date_col)[value_col].agg(agg).reset_index()
    
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(aggregated[date_col], aggregated[value_col])
    ax.set_title(f'{value_col} over Time ({agg})')
    ax.set_xlabel(date_col)
    ax.set_ylabel(value_col)
    ax.tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    
    return output_path
