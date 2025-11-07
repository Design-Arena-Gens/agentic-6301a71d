"""Agent for frequency analysis."""

from typing import List, Dict
import pandas as pd
from .base import BaseAgent
from ..models import InsightRecommendation


class FrequencyAnalyzerAgent(BaseAgent):
    """Analyzes ad frequency and fatigue."""

    FREQUENCY_HIGH_THRESHOLD = 3.0  # 3+ impressions per user
    FREQUENCY_CRITICAL_THRESHOLD = 5.0  # 5+ is critical

    def analyze(self, df: pd.DataFrame, column_mapping: Dict[str, str]) -> List[InsightRecommendation]:
        """Analyze frequency and provide insights."""
        insights = []

        frequency_col = self._get_column(df, column_mapping, "frequency")
        ctr_col = self._get_column(df, column_mapping, "ctr")
        ctr_drop_col = self._get_column(df, column_mapping, "ctr_drop")

        if frequency_col is None:
            return insights

        for idx, row in df.iterrows():
            frequency = row.get(frequency_col.name) if frequency_col.name in row else None

            if pd.isna(frequency) or frequency is None:
                continue

            ad_info = self._extract_ad_info(row, column_mapping)
            metrics = {"frequency": float(frequency)}

            ctr = row.get(ctr_col.name) if ctr_col is not None and ctr_col.name in row else None
            ctr_drop = row.get(ctr_drop_col.name) if ctr_drop_col is not None and ctr_drop_col.name in row else None

            if ctr is not None and not pd.isna(ctr):
                metrics["ctr"] = float(ctr)
            if ctr_drop is not None and not pd.isna(ctr_drop):
                metrics["ctr_drop"] = float(ctr_drop)

            # Critical frequency with CTR drop
            if frequency >= self.FREQUENCY_CRITICAL_THRESHOLD:
                if ctr_drop and abs(ctr_drop) > 15:
                    insights.append(InsightRecommendation(
                        type="pause",
                        condition=f"Critical frequency ({frequency:.1f}) with CTR decline",
                        recommendation="Severe ad fatigue. Pause ad immediately. Audience has seen it too many times. Launch new creative.",
                        priority="high",
                        metrics=metrics,
                        ad_identifiers=ad_info
                    ))
                else:
                    insights.append(InsightRecommendation(
                        type="fix",
                        condition=f"Critical frequency ({frequency:.1f})",
                        recommendation="High ad fatigue risk. Cap frequency, expand audience, or rotate in fresh creative.",
                        priority="high",
                        metrics=metrics,
                        ad_identifiers=ad_info
                    ))

            # High frequency warning
            elif frequency >= self.FREQUENCY_HIGH_THRESHOLD:
                insights.append(InsightRecommendation(
                    type="test",
                    condition=f"Elevated frequency ({frequency:.1f})",
                    recommendation="Monitor for fatigue. Consider audience expansion or new creative variants.",
                    priority="medium",
                    metrics=metrics,
                    ad_identifiers=ad_info
                ))

            # Healthy frequency
            elif frequency < self.FREQUENCY_HIGH_THRESHOLD:
                if frequency >= 1.5:  # Sweet spot
                    insights.append(InsightRecommendation(
                        type="keep",
                        condition=f"Optimal frequency ({frequency:.1f})",
                        recommendation="Frequency in healthy range. Continue current pacing.",
                        priority="low",
                        metrics=metrics,
                        ad_identifiers=ad_info
                    ))

        return insights

    def _extract_ad_info(self, row, column_mapping: Dict[str, str]) -> Dict[str, str]:
        """Extract ad identification information."""
        info = {}

        for standard_name in ["campaign_name", "ad_set_name", "ad_name", "ad_id"]:
            col = column_mapping.get(standard_name)
            if col and col in row and not pd.isna(row[col]):
                info[standard_name] = str(row[col])

        return info
