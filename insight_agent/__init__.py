"""InsightAgent Engine - Headless Python library for marketing analysis."""

from .engine import InsightEngine
from .models import AnalysisRequest, AnalysisResponse, InsightRecommendation

__version__ = "0.1.0"
__all__ = ["InsightEngine", "AnalysisRequest", "AnalysisResponse", "InsightRecommendation"]
