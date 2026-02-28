"""
Data Analysis Pipeline - Enterprise-ready data analysis automation

Version: 1.0.0
Author: Abdalrhman Morida
Email: abdalrhman30x@gmail.com
GitHub: https://github.com/Abdalrhman10x
"""

__version__ = "1.0.0"
__author__ = "Abdalrhman Morida"
__email__ = "abdalrhman30x@gmail.com"
__license__ = "MIT"

from .pipelines.client_pipeline import run_client_pipeline
from .pipelines.enhanced_pipeline import run_enhanced_pipeline

# Value-added services
from .services.alerts.alert_system import BusinessAlertSystem
from .services.tracking.insight_tracker import InsightTracker
from .services.nlp.natural_language import NaturalLanguageGenerator
from .services.roi.roi_calculator import ROICalculator

__all__ = [
    # Version info
    "__version__",
    "__author__",
    "__email__",
    "__license__",
    # Pipelines
    "run_client_pipeline",
    "run_enhanced_pipeline",
    # Value-added services
    "BusinessAlertSystem",
    "InsightTracker",
    "NaturalLanguageGenerator",
    "ROICalculator",
]
