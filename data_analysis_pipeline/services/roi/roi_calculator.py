"""
Author: Abdalrhman Morida
Email: abdalrhman30x@gmail.com
GitHub: https://github.com/Abdalrhman10x
------
ROI Calculator - Calculate and track business value from analytics
"""
from typing import Dict, List, Any, Optional
from datetime import datetime
from pathlib import Path
import json


class ROICalculator:
    """
    Calculate and track ROI from data analysis initiatives.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None, notifier=None):
        """
        Initialize ROI calculator.

        Args:
            config: Configuration with cost rates, etc.
            notifier: Optional NotificationService instance for milestone alerts
        """
        self.config = config or {}
        self.hourly_rate = self.config.get('hourly_rate', 100)
        self.projects = self._load_projects()
        self.notifier = notifier

        # ROI milestone tracking
        self.roi_config = self.config.get('notifications', {}).get('roi_milestones', {})
        self.milestones_enabled = self.roi_config.get('enabled', False)
        self.milestone_thresholds = self.roi_config.get('milestones_pct', [100, 200, 500, 1000])
    
    def _load_projects(self) -> List[Dict[str, Any]]:
        """Load tracked projects."""
        projects_file = Path("roi_projects.json")
        if projects_file.exists():
            with open(projects_file, 'r') as f:
                return json.load(f).get('projects', [])
        return []
    
    def _save_projects(self):
        """Save projects to file."""
        projects_file = Path("roi_projects.json")
        projects_file.parent.mkdir(parents=True, exist_ok=True)
        with open(projects_file, 'w') as f:
            json.dump({
                'last_updated': datetime.now().isoformat(),
                'projects': self.projects
            }, f, indent=2, default=str)
    
    def create_project(
        self,
        project_name: str,
        company: str,
        start_date: str,
        analyst_hours: float = 0,
        infrastructure_cost: float = 0
    ) -> Dict[str, Any]:
        """
        Create a new analytics project for ROI tracking.
        
        Args:
            project_name: Project name
            company: Company/client name
            start_date: Project start date
            analyst_hours: Estimated/actual analyst hours
            infrastructure_cost: Infrastructure/tooling costs
            
        Returns:
            Project record
        """
        project = {
            'id': f"ROI-{len(self.projects) + 1:04d}",
            'name': project_name,
            'company': company,
            'start_date': start_date,
            'created_at': datetime.now().isoformat(),
            'costs': {
                'analyst_hours': analyst_hours,
                'analyst_cost': analyst_hours * self.hourly_rate,
                'infrastructure_cost': infrastructure_cost,
                'other_costs': 0,
                'total_cost': (analyst_hours * self.hourly_rate) + infrastructure_cost
            },
            'benefits': [],
            'total_benefit': 0,
            'roi_pct': 0,
            'payback_days': 0,
            'status': 'active'
        }
        
        self.projects.append(project)
        self._save_projects()
        
        return project
    
    def add_benefit(
        self,
        project_id: str,
        benefit_type: str,
        description: str,
        amount: float,
        frequency: str = 'one-time',
        realized_date: Optional[str] = None
    ) -> bool:
        """
        Add a benefit/return to a project.
        
        Args:
            project_id: Project ID
            benefit_type: Type of benefit (revenue_increase, cost_reduction, time_savings, etc.)
            description: Description of the benefit
            amount: Monetary value
            frequency: one-time, monthly, quarterly, annual
            realized_date: When benefit was realized
            
        Returns:
            True if added successfully
        """
        for project in self.projects:
            if project['id'] == project_id:
                benefit = {
                    'type': benefit_type,
                    'description': description,
                    'amount': amount,
                    'frequency': frequency,
                    'realized_date': realized_date or datetime.now().isoformat(),
                    'annualized_value': self._annualize(amount, frequency)
                }
                
                project['benefits'].append(benefit)
                project['total_benefit'] = sum(b['annualized_value'] for b in project['benefits'])
                
                # Recalculate ROI
                self._calculate_roi(project)
                
                self._save_projects()
                return True
        
        return False
    
    def _annualize(self, amount: float, frequency: str) -> float:
        """Convert benefit to annualized value."""
        multipliers = {
            'one-time': 1,
            'monthly': 12,
            'quarterly': 4,
            'annual': 1
        }
        return amount * multipliers.get(frequency, 1)
    
    def _calculate_roi(self, project: Dict[str, Any]):
        """Calculate ROI metrics for a project and notify on milestones."""
        total_cost = project['costs']['total_cost']
        total_benefit = project['total_benefit']

        # Track previous ROI for milestone detection
        previous_roi = project.get('roi_pct', 0)

        if total_cost > 0:
            project['roi_pct'] = ((total_benefit - total_cost) / total_cost) * 100

            # Calculate payback period (in days)
            daily_benefit = total_benefit / 365
            if daily_benefit > 0:
                project['payback_days'] = total_cost / daily_benefit
            else:
                project['payback_days'] = float('inf')
        else:
            project['roi_pct'] = 0
            project['payback_days'] = 0

        # Check for milestone achievements
        if self.milestones_enabled and self.notifier:
            current_roi = project['roi_pct']
            for milestone in self.milestone_thresholds:
                # Check if we just crossed this milestone
                if previous_roi < milestone <= current_roi:
                    self.notifier.notify_roi_milestone(
                        project_id=project['id'],
                        roi_pct=current_roi,
                        milestone_pct=milestone
                    )
    
    def update_costs(
        self,
        project_id: str,
        analyst_hours: Optional[float] = None,
        infrastructure_cost: Optional[float] = None,
        other_costs: Optional[float] = None
    ) -> bool:
        """
        Update project costs.
        
        Args:
            project_id: Project ID
            analyst_hours: Updated analyst hours
            infrastructure_cost: Updated infrastructure cost
            other_costs: Other costs
            
        Returns:
            True if updated successfully
        """
        for project in self.projects:
            if project['id'] == project_id:
                if analyst_hours is not None:
                    project['costs']['analyst_hours'] = analyst_hours
                    project['costs']['analyst_cost'] = analyst_hours * self.hourly_rate
                
                if infrastructure_cost is not None:
                    project['costs']['infrastructure_cost'] = infrastructure_cost
                
                if other_costs is not None:
                    project['costs']['other_costs'] = other_costs
                
                # Recalculate total
                project['costs']['total_cost'] = (
                    project['costs']['analyst_cost'] +
                    project['costs']['infrastructure_cost'] +
                    project['costs']['other_costs']
                )
                
                # Recalculate ROI
                self._calculate_roi(project)
                
                self._save_projects()
                return True
        
        return False
    
    def get_project_summary(self, project_id: str) -> Optional[Dict[str, Any]]:
        """Get summary for a specific project."""
        for project in self.projects:
            if project['id'] == project_id:
                return {
                    'id': project['id'],
                    'name': project['name'],
                    'company': project['company'],
                    'status': project['status'],
                    'total_cost': project['costs']['total_cost'],
                    'total_benefit': project['total_benefit'],
                    'roi_pct': project['roi_pct'],
                    'payback_days': round(project['payback_days'], 1),
                    'benefit_count': len(project['benefits'])
                }
        return None
    
    def get_portfolio_summary(self) -> Dict[str, Any]:
        """
        Get summary of all projects (portfolio view).
        
        Returns:
            Portfolio summary
        """
        if not self.projects:
            return {'total_projects': 0}
        
        active_projects = [p for p in self.projects if p['status'] == 'active']
        
        total_investment = sum(p['costs']['total_cost'] for p in self.projects)
        total_return = sum(p['total_benefit'] for p in self.projects)
        
        avg_roi = 0
        if total_investment > 0:
            avg_roi = ((total_return - total_investment) / total_investment) * 100
        
        projects_with_positive_roi = [p for p in self.projects if p['roi_pct'] > 0]
        
        return {
            'total_projects': len(self.projects),
            'active_projects': len(active_projects),
            'total_investment': total_investment,
            'total_return': total_return,
            'net_value': total_return - total_investment,
            'average_roi_pct': round(avg_roi, 1),
            'success_rate_pct': round(len(projects_with_positive_roi) / len(self.projects) * 100, 1) if self.projects else 0,
            'average_payback_days': round(sum(p['payback_days'] for p in self.projects if p['payback_days'] > 0) / len(self.projects), 1) if self.projects else 0
        }
    
    def generate_roi_report(self, project_id: Optional[str] = None) -> str:
        """
        Generate ROI report.
        
        Args:
            project_id: Optional specific project ID
            
        Returns:
            Formatted report
        """
        if project_id:
            # Single project report
            project = next((p for p in self.projects if p['id'] == project_id), None)
            if not project:
                return "Project not found."
            
            report = f"""
╔══════════════════════════════════════════════════════════════╗
║              PROJECT ROI REPORT                               ║
╠══════════════════════════════════════════════════════════════╣
║  Project: {project['name']:<50} ║
║  Company: {project['company']:<50} ║
║  ID: {project['id']:<55} ║
╚══════════════════════════════════════════════════════════════╝

💰 INVESTMENT
────────────────────────────────────────────────────────────────
  Analyst Hours:       {project['costs']['analyst_hours']:,.1f} hours
  Analyst Cost:        ${project['costs']['analyst_cost']:,.2f}
  Infrastructure:      ${project['costs']['infrastructure_cost']:,.2f}
  Other Costs:         ${project['costs']['other_costs']:,.2f}
  ────────────────────────────────────────
  Total Investment:    ${project['costs']['total_cost']:,.2f}

📈 RETURNS
────────────────────────────────────────────────────────────────
"""
            
            for benefit in project['benefits']:
                report += f"  • {benefit['description']}\n"
                report += f"    Type: {benefit['type']} | Value: ${benefit['annualized_value']:,.2f}/year\n\n"
            
            report += f"""
  ────────────────────────────────────────
  Total Annual Return: ${project['total_benefit']:,.2f}

📊 ROI METRICS
────────────────────────────────────────────────────────────────
  ROI:                 {project['roi_pct']:+,.1f}%
  Payback Period:      {project['payback_days']:.0f} days
  Net Value:           ${project['total_benefit'] - project['costs']['total_cost']:,.2f}

"""
        else:
            # Portfolio report
            summary = self.get_portfolio_summary()
            
            report = f"""
╔══════════════════════════════════════════════════════════════╗
║           ANALYTICS PORTFOLIO ROI REPORT                      ║
╠══════════════════════════════════════════════════════════════╣
║  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}                            ║
╚══════════════════════════════════════════════════════════════╝

📊 PORTFOLIO SUMMARY
────────────────────────────────────────────────────────────────
  Total Projects:      {summary['total_projects']}
  Active Projects:     {summary['active_projects']}
  Success Rate:        {summary['success_rate_pct']}%

💰 FINANCIAL SUMMARY
────────────────────────────────────────────────────────────────
  Total Investment:    ${summary['total_investment']:,.2f}
  Total Return:        ${summary['total_return']:,.2f}
  Net Value:           ${summary['net_value']:,.2f}
  Average ROI:         {summary['average_roi_pct']:+,.1f}%
  Avg Payback:         {summary['average_payback_days']:.0f} days

🏆 TOP PERFORMING PROJECTS
────────────────────────────────────────────────────────────────
"""
            
            sorted_projects = sorted(self.projects, key=lambda x: x['roi_pct'], reverse=True)
            for project in sorted_projects[:5]:
                report += f"  ⭐ {project['name']}: ROI {project['roi_pct']:+,.1f}% | Payback: {project['payback_days']:.0f} days\n"
        
        return report
    
    def export_to_csv(self, output_path: Path) -> Path:
        """
        Export projects to CSV.
        
        Args:
            output_path: Path to save CSV
            
        Returns:
            Path to saved file
        """
        import pandas as pd
        
        if not self.projects:
            return output_path
        
        rows = []
        for project in self.projects:
            rows.append({
                'project_id': project['id'],
                'project_name': project['name'],
                'company': project['company'],
                'status': project['status'],
                'total_cost': project['costs']['total_cost'],
                'total_benefit': project['total_benefit'],
                'roi_pct': project['roi_pct'],
                'payback_days': project['payback_days'],
                'net_value': project['total_benefit'] - project['costs']['total_cost']
            })
        
        df = pd.DataFrame(rows)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_path, index=False)
        
        return output_path
