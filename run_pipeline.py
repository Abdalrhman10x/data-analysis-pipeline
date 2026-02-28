#!/usr/bin/env python3
"""
Author: Abdalrhman Morida
Email: abdalrhman30x@gmail.com
GitHub: https://github.com/Abdalrhman10x
------
Command-line interface for running the data analysis pipeline.

Usage:
    python run_pipeline.py data.csv [options]
    
Examples:
    python run_pipeline.py sales.csv
    python run_pipeline.py data.csv --date-column order_date --target revenue
    python run_pipeline.py data.csv --company "Acme Corp" --project "Q1 Analysis"
"""
import argparse
import sys
from pathlib import Path


def main():
    """Main entry point for the pipeline CLI."""
    parser = argparse.ArgumentParser(
        description="Run the data analysis pipeline on any CSV file.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run_pipeline.py sales.csv
  python run_pipeline.py data.csv --date-column order_date --target revenue
  python run_pipeline.py employees.csv --company "Acme Corp" --project "HR Analysis"
  python run_pipeline.py data.csv --output ./results --enhanced
        """
    )
    
    parser.add_argument(
        "data_path",
        type=str,
        help="Path to input CSV file"
    )
    parser.add_argument(
        "--output", "-o",
        type=str,
        default="artifacts",
        help="Output directory for artifacts (default: artifacts)"
    )
    parser.add_argument(
        "--config", "-c",
        type=str,
        default="configs/config.yaml",
        help="Path to configuration YAML file (default: configs/config.yaml)"
    )
    parser.add_argument(
        "--date-column", "-d",
        type=str,
        default=None,
        help="Name of date column for time-based features"
    )
    parser.add_argument(
        "--target", "-t",
        type=str,
        default=None,
        help="Target column for focused analysis"
    )
    parser.add_argument(
        "--company",
        type=str,
        default=None,
        help="Company name for report customization"
    )
    parser.add_argument(
        "--project",
        type=str,
        default="Data Analysis",
        help="Project name for report customization (default: Data Analysis)"
    )
    parser.add_argument(
        "--industry",
        type=str,
        choices=["retail", "saas", "healthcare", "finance", "manufacturing", "marketing", "hr"],
        default=None,
        help="Industry template to use"
    )
    parser.add_argument(
        "--enhanced",
        action="store_true",
        help="Use enhanced pipeline with all business value features"
    )
    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Suppress detailed output"
    )
    parser.add_argument(
        "--version", "-v",
        action="version",
        version="%(prog)s 1.0.0"
    )
    
    args = parser.parse_args()
    
    # Validate input file
    data_file = Path(args.data_path)
    if not data_file.exists():
        print(f"❌ Error: File not found: {data_file}")
        sys.exit(1)
    
    if not data_file.suffix.lower() == ".csv":
        print(f"⚠️  Warning: File may not be a CSV (extension: {data_file.suffix})")
    
    # Build business context
    business_context = {}
    if args.company:
        business_context["company"] = args.company
    if args.project:
        business_context["project"] = args.project
    
    # Print header
    if not args.quiet:
        print("=" * 60)
        print("🚀 Data Analysis Pipeline")
        print("=" * 60)
        print(f"📁 Input: {data_file.absolute()}")
        print(f"📂 Output: {Path(args.output).absolute()}")
        if args.date_column:
            print(f"📅 Date Column: {args.date_column}")
        if args.target:
            print(f"🎯 Target: {args.target}")
        if args.industry:
            print(f"🏭 Industry: {args.industry}")
        if business_context:
            print(f"🏢 Context: {business_context}")
        print(f"🔧 Mode: {'Enhanced' if args.enhanced else 'Standard'}")
        print("=" * 60)
        print()
    
    # Run pipeline
    try:
        if args.enhanced:
            from data_analysis_pipeline import run_enhanced_pipeline
            
            artifact_path, metadata, value_services = run_enhanced_pipeline(
                data_path=str(data_file),
                artifacts_root=args.output,
                config_path=args.config,
                date_column=args.date_column,
                target_column=args.target,
                business_context=business_context if business_context else None,
                industry_template=args.industry
            )
        else:
            from data_analysis_pipeline import run_client_pipeline
            
            artifact_path, metadata = run_client_pipeline(
                data_path=str(data_file),
                artifacts_root=args.output,
                config_path=args.config,
                date_column=args.date_column
            )
            value_services = {}
        
        # Print results
        if args.quiet:
            print(f"✅ Pipeline completed: {artifact_path}")
        else:
            print()
            print("=" * 60)
            print("✅ Pipeline Completed Successfully!")
            print("=" * 60)
            print(f"\n📁 Output Directory: {artifact_path}")
            print(f"📊 Status: {metadata.get('status', 'unknown')}")
            
            if not args.enhanced:
                print(f"📝 Insights Generated: {len(metadata.get('key_insights', []))}")
            else:
                print(f"📝 Insights Generated: {len(metadata.get('key_insights', []))}")
                print(f"💼 Business Insights: {len(metadata.get('business_insights', []))}")
                
                if 'alerts' in value_services:
                    alerts_summary = value_services['alerts'].get_alert_summary()
                    print(f"🚨 Alerts Detected: {alerts_summary.get('total', 0)}")
                
                if 'tracker' in value_services:
                    tracker_summary = value_services['tracker'].get_summary()
                    print(f"📋 Insights Tracked: {tracker_summary.get('total', 0)}")
                
                if 'roi' in value_services:
                    roi_summary = value_services['roi'].get_portfolio_summary()
                    print(f"💰 ROI Tracked: ${roi_summary.get('total_return', 0):,.0f}")
            
            # List generated files
            print("\n📂 Generated Files:")
            if artifact_path.exists():
                for item in sorted(artifact_path.rglob("*")):
                    if item.is_file():
                        rel_path = item.relative_to(artifact_path)
                        size = item.stat().st_size
                        print(f"   {rel_path} ({size:,} bytes)")
            
            print("\n" + "=" * 60)
            print("📖 Next Steps:")
            print("   1. Review reports in the output directory")
            print("   2. Open final_report.md for detailed analysis")
            print("   3. Open storytelling_report.md for executive summary")
            print("   4. Check figures/ for visualizations")
            if args.enhanced:
                print("   5. Check alerts.json for any critical issues")
                print("   6. Review insights.csv for action items")
                print("   7. Check roi_tracking.csv for value tracking")
            print("=" * 60)
        
        # Exit with appropriate code
        sys.exit(0 if metadata.get("status") == "completed" else 1)
        
    except ImportError as e:
        print(f"❌ Error: Could not import pipeline module: {e}")
        print("\n💡 Make sure you're running from the project directory or")
        print("   install the package with: pip install -e .")
        sys.exit(1)
        
    except Exception as e:
        print(f"❌ Pipeline failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
