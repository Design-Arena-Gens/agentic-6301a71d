"""Agent for ROAS analysis."""

from typing import List, Dict
import pandas as pd
from .base import BaseAgent
from ..models import InsightRecommendation


class ROASAnalyzerAgent(BaseAgent):
    """Analyzes ROAS metrics and provides recommendations."""

    def analyze(self, df: pd.DataFrame, column_mapping: Dict[str, str]) -> List[InsightRecommendation]:
        """Analyze ROAS and provide insights."""
        insights = []

        roas_col = self._get_column(df, column_mapping, "roas")
        frequency_col = self._get_column(df, column_mapping, "frequency")
        ctr_col = self._get_column(df, column_mapping, "ctr")

        if roas_col is None:
            return insights

        # Iterate through each row
        for idx, row in df.iterrows():
            roas = row.get(roas_col.name) if roas_col.name in row else None

            if pd.isna(roas) or roas is None:
                continue

            ad_info = self._extract_ad_info(row, column_mapping)

            # ROAS 1-2: Test new creatives
            if 1 <= roas <= 2:
                recommendation = (
                    "Test 2-3 new hooks/thumbnails; rotate in new ad; cap frequency. "
                    "ROAS is marginal - creative refresh needed."
                )

                metrics = {"roas": float(roas)}
                if frequency_col is not None and frequency_col.name in row:
                    metrics["frequency"] = float(row[frequency_col.name])

                insights.append(InsightRecommendation(
                    type="test",
                    condition=f"ROAS between 1-2 (current: {roas:.2f})",
                    recommendation=recommendation,
                    priority="high",
                    metrics=metrics,
                    ad_identifiers=ad_info
                ))

            # ROAS < 1: Pause or major fix
            elif roas < 1:
                insights.append(InsightRecommendation(
                    type="pause",
                    condition=f"ROAS below 1 (current: {roas:.2f})",
                    recommendation="Pause ad immediately. Not profitable. Review targeting, creative, and offer.",
                    priority="high",
                    metrics={"roas": float(roas)},
                    ad_identifiers=ad_info
                ))

            # ROAS 2-3: Optimize
            elif 2 <= roas < 3:
                insights.append(InsightRecommendation(
                    type="fix",
                    condition=f"ROAS between 2-3 (current: {roas:.2f})",
                    recommendation="Good performance. Optimize targeting and test scaling. Monitor frequency.",
                    priority="medium",
                    metrics={"roas": float(roas)},
                    ad_identifiers=ad_info
                ))

            # ROAS >= 3: Keep and scale
            elif roas >= 3:
                insights.append(InsightRecommendation(
                    type="keep",
                    condition=f"ROAS 3+ (current: {roas:.2f})",
                    recommendation="Excellent performance. Scale budget carefully while monitoring metrics.",
                    priority="low",
                    metrics={"roas": float(roas)},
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
