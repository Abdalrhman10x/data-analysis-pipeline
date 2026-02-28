"""
Author: Abdalrhman Morida
Email: abdalrhman30x@gmail.com
GitHub: https://github.com/Abdalrhman10x
------
Insight-to-Action Tracking System - Track insights from discovery to business impact
"""
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
import pandas as pd


class InsightTracker:
    """
    Track insights from discovery through action to measurable business outcomes.
    Enables ROI calculation and accountability.
    """
    
    def __init__(self, storage_path: Optional[Path] = None):
        """
        Initialize insight tracker.
        
        Args:
            storage_path: Path to store insights database (JSON file)
        """
        self.storage_path = storage_path or Path("insights_database.json")
        self.insights = self._load_insights()
    
    def _load_insights(self) -> List[Dict[str, Any]]:
        """Load insights from storage."""
        if self.storage_path.exists():
            with open(self.storage_path, 'r') as f:
                data = json.load(f)
                return data.get('insights', [])
        return []
    
    def _save_insights(self):
        """Save insights to storage."""
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.storage_path, 'w') as f:
            json.dump({
                'last_updated': datetime.now().isoformat(),
                'total_insights': len(self.insights),
                'insights': self.insights
            }, f, indent=2, default=str)
    
    def add_insight(
        self,
        insight_text: str,
        source: str,
        metric: Optional[str] = None,
        segment: Optional[str] = None,
        severity: str = "medium",
        estimated_impact: Optional[float] = None,
        assigned_to: Optional[str] = None,
        due_date: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Add a new insight to track.
        
        Args:
            insight_text: The insight description
            source: Where the insight came from (report name, analysis, etc.)
            metric: Related metric/KPI
            segment: Related segment (region, department, etc.)
            severity: Priority level (low, medium, high, critical)
            estimated_impact: Estimated financial impact in currency units
            assigned_to: Person/team responsible for action
            due_date: Target date for action
            
        Returns:
            The created insight record
        """
        insight = {
            'id': f"INS-{len(self.insights) + 1:04d}",
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat(),
            'status': 'identified',
            'insight': insight_text,
            'source': source,
            'metric': metric,
            'segment': segment,
            'severity': severity,
            'estimated_impact': estimated_impact,
            'assigned_to': assigned_to,
            'due_date': due_date,
            'action_taken': None,
            'action_date': None,
            'outcome': None,
            'actual_impact': None,
            'roi': None,
            'closed_at': None
        }
        
        self.insights.append(insight)
        self._save_insights()
        
        return insight
    
    def update_status(
        self,
        insight_id: str,
        status: str,
        action_taken: Optional[str] = None,
        outcome: Optional[str] = None,
        actual_impact: Optional[float] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Update an insight's status and outcomes.
        
        Args:
            insight_id: The insight ID (e.g., "INS-0001")
            status: New status (identified, assigned, in_progress, completed, closed)
            action_taken: Description of action taken
            outcome: Description of the outcome
            actual_impact: Actual measured impact
            
        Returns:
            Updated insight or None if not found
        """
        for insight in self.insights:
            if insight['id'] == insight_id:
                insight['status'] = status
                insight['updated_at'] = datetime.now().isoformat()
                
                if action_taken:
                    insight['action_taken'] = action_taken
                    insight['action_date'] = datetime.now().isoformat()
                
                if outcome:
                    insight['outcome'] = outcome
                
                if actual_impact is not None:
                    insight['actual_impact'] = actual_impact
                    # Calculate ROI if we have estimated impact
                    if insight.get('estimated_impact') and insight['estimated_impact'] > 0:
                        insight['roi'] = ((actual_impact - insight['estimated_impact']) / insight['estimated_impact']) * 100
                
                if status in ['completed', 'closed']:
                    insight['closed_at'] = datetime.now().isoformat()
                
                self._save_insights()
                return insight
        
        return None
    
    def get_insights_by_status(self, status: str) -> List[Dict[str, Any]]:
        """Get all insights with a specific status."""
        return [i for i in self.insights if i['status'] == status]
    
    def get_insights_by_assignee(self, assigned_to: str) -> List[Dict[str, Any]]:
        """Get all insights assigned to a person/team."""
        return [i for i in self.insights if i.get('assigned_to') == assigned_to]
    
    def get_overdue_insights(self) -> List[Dict[str, Any]]:
        """Get insights past their due date."""
        today = datetime.now().date()
        overdue = []
        
        for insight in self.insights:
            if insight.get('due_date') and insight['status'] not in ['completed', 'closed']:
                due = datetime.fromisoformat(insight['due_date']).date()
                if due < today:
                    overdue.append(insight)
        
        return overdue
    
    def get_summary(self) -> Dict[str, Any]:
        """
        Get summary statistics of all insights.
        
        Returns:
            Dictionary with insight summary
        """
        if not self.insights:
            return {'total': 0}
        
        by_status = {}
        by_severity = {}
        total_estimated = 0
        total_actual = 0
        closed_count = 0
        
        for insight in self.insights:
            status = insight.get('status', 'unknown')
            severity = insight.get('severity', 'unknown')
            
            by_status[status] = by_status.get(status, 0) + 1
            by_severity[severity] = by_severity.get(severity, 0) + 1
            
            if insight.get('estimated_impact'):
                total_estimated += insight['estimated_impact']
            
            if insight.get('actual_impact'):
                total_actual += insight['actual_impact']
                closed_count += 1
        
        return {
            'total': len(self.insights),
            'by_status': by_status,
            'by_severity': by_severity,
            'total_estimated_impact': total_estimated,
            'total_actual_impact': total_actual,
            'closed_insights': closed_count,
            'closure_rate': round(closed_count / len(self.insights) * 100, 1) if self.insights else 0,
            'average_roi': self._calculate_average_roi()
        }
    
    def _calculate_average_roi(self) -> Optional[float]:
        """Calculate average ROI across closed insights."""
        rois = [i['roi'] for i in self.insights if i.get('roi') is not None]
        if rois:
            return round(sum(rois) / len(rois), 1)
        return None
    
    def export_to_csv(self, output_path: Path) -> Path:
        """
        Export insights to CSV for reporting.
        
        Args:
            output_path: Path to save CSV file
            
        Returns:
            Path to saved file
        """
        if not self.insights:
            return output_path
        
        df = pd.DataFrame(self.insights)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_path, index=False)
        
        return output_path
    
    def generate_executive_report(self) -> str:
        """
        Generate executive summary report of insights and actions.
        
        Returns:
            Formatted report text
        """
        summary = self.get_summary()
        
        report = f"""
╔══════════════════════════════════════════════════════════════╗
║           INSIGHT-TO-ACTION EXECUTIVE REPORT                  ║
╠══════════════════════════════════════════════════════════════╣
║  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}                          ║
╚══════════════════════════════════════════════════════════════╝

📊 PORTFOLIO SUMMARY
────────────────────────────────────────────────────────────────
  Total Insights Identified:     {summary.get('total', 0)}
  Insights Closed:               {summary.get('closed_insights', 0)}
  Closure Rate:                  {summary.get('closure_rate', 0)}%
  Average ROI:                   {summary.get('average_roi', 'N/A')}%

📈 BY STATUS
────────────────────────────────────────────────────────────────
"""
        
        for status, count in summary.get('by_status', {}).items():
            report += f"  {status.title():20} {count:5}\n"
        
        report += f"""
📊 BY SEVERITY
────────────────────────────────────────────────────────────────
"""
        
        for severity, count in summary.get('by_severity', {}).items():
            report += f"  {severity.title():20} {count:5}\n"
        
        report += f"""
💰 IMPACT SUMMARY
────────────────────────────────────────────────────────────────
  Estimated Total Impact:  ${summary.get('total_estimated_impact', 0):,.0f}
  Actual Total Impact:     ${summary.get('total_actual_impact', 0):,.0f}

🚨 OVERDUE ACTIONS
────────────────────────────────────────────────────────────────
"""
        
        overdue = self.get_overdue_insights()
        if overdue:
            for insight in overdue[:5]:
                report += f"  ⚠️  {insight['id']}: {insight['insight'][:50]}...\n"
                report += f"      Assigned to: {insight.get('assigned_to', 'Unassigned')}\n"
        else:
            report += "  ✅ No overdue actions\n"
        
        report += f"""
🏆 TOP CLOSED INSIGHTS (by Impact)
────────────────────────────────────────────────────────────────
"""
        
        closed = [i for i in self.insights if i.get('actual_impact')]
        closed.sort(key=lambda x: x.get('actual_impact', 0), reverse=True)
        
        for insight in closed[:5]:
            report += f"  ⭐ {insight['id']}: {insight.get('outcome', 'N/A')[:50]}...\n"
            report += f"      Impact: ${insight.get('actual_impact', 0):,.0f} | ROI: {insight.get('roi', 0):.0f}%\n"
        
        return report
    
    def add_insights_from_analysis(
        self,
        analysis_results: Dict[str, Any],
        source: str,
        auto_assign: bool = True,
        default_assignee: str = "Analytics Team"
    ) -> List[Dict[str, Any]]:
        """
        Automatically add insights from analysis results.
        
        Args:
            analysis_results: Results from run_analysis()
            source: Source report/analysis name
            auto_assign: Whether to auto-assign insights
            default_assignee: Default assignee for insights
            
        Returns:
            List of created insights
        """
        created = []
        
        # Add business insights
        for insight_text in analysis_results.get('business_insights', []):
            # Try to extract metric from insight
            metric = None
            segment = None
            
            if 'salary' in insight_text.lower():
                metric = 'salary'
            elif 'sales' in insight_text.lower():
                metric = 'sales'
            elif 'revenue' in insight_text.lower():
                metric = 'revenue'
            
            if 'department' in insight_text.lower():
                segment = 'department'
            elif 'region' in insight_text.lower():
                segment = 'region'
            
            insight = self.add_insight(
                insight_text=insight_text,
                source=source,
                metric=metric,
                segment=segment,
                severity='medium',
                assigned_to=default_assignee if auto_assign else None
            )
            created.append(insight)
        
        # Add correlation-based insights
        for corr in analysis_results.get('correlations', {}).get('high_correlations', [])[:3]:
            insight_text = f"Strong {corr['relationship']} correlation between {corr['feature1']} and {corr['feature2']} (r={corr['correlation']})"
            insight = self.add_insight(
                insight_text=insight_text,
                source=source,
                metric=corr['feature1'],
                severity='low',
                assigned_to=default_assignee if auto_assign else None
            )
            created.append(insight)
        
        return created
