"""Base agent class for all specialized agents."""

from abc import ABC, abstractmethod
from typing import Dict, Any, List
import pandas as pd
from ..models import InsightRecommendation


class BaseAgent(ABC):
    """Base class for all analysis agents."""

    def __init__(self, llm_client=None):
        """Initialize agent with optional LLM client."""
        self.llm_client = llm_client
        self.name = self.__class__.__name__

    @abstractmethod
    def analyze(self, df: pd.DataFrame, column_mapping: Dict[str, str]) -> List[InsightRecommendation]:
        """
        Analyze data and return insights.

        Args:
            df: DataFrame with marketing data
            column_mapping: Mapping of identified columns

        Returns:
            List of insight recommendations
        """
        pass

    def _get_column(self, df: pd.DataFrame, column_mapping: Dict[str, str], standard_name: str):
        """Get column from DataFrame using mapping."""
        actual_column = column_mapping.get(standard_name)
        if actual_column and actual_column in df.columns:
            return df[actual_column]
        return None

    def _safe_divide(self, numerator, denominator, default=0):
        """Safely divide, handling zero division."""
        if denominator == 0 or pd.isna(denominator):
            return default
        return numerator / denominator
