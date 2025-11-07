"""Agent for CTR analysis."""

from typing import List, Dict
import pandas as pd
from .base import BaseAgent
from ..models import InsightRecommendation


class CTRAnalyzerAgent(BaseAgent):
    """Analyzes CTR metrics and trends."""

    CTR_HEALTHY_THRESHOLD = 1.0  # 1% CTR considered healthy
    CTR_DROP_THRESHOLD = 20  # 20% drop is concerning

    def analyze(self, df: pd.DataFrame, column_mapping: Dict[str, str]) -> List[InsightRecommendation]:
        """Analyze CTR and provide insights."""
        insights = []

        ctr_col = self._get_column(df, column_mapping, "ctr")
        ctr_7d_col = self._get_column(df, column_mapping, "ctr_7d")
        ctr_prev7_col = self._get_column(df, column_mapping, "ctr_prev7")
        ctr_drop_col = self._get_column(df, column_mapping, "ctr_drop")

        if ctr_col is None:
            return insights

        for idx, row in df.iterrows():
            ctr = row.get(ctr_col.name) if ctr_col.name in row else None

            if pd.isna(ctr) or ctr is None:
                continue

            ad_info = self._extract_ad_info(row, column_mapping)
            metrics = {"ctr": float(ctr)}

            # Check for CTR drop
            if ctr_drop_col is not None and ctr_drop_col.name in row:
                ctr_drop = row[ctr_drop_col.name]
                if not pd.isna(ctr_drop):
                    metrics["ctr_drop_vs_prev7"] = float(ctr_drop)

                    if abs(ctr_drop) > self.CTR_DROP_THRESHOLD:
                        insights.append(InsightRecommendation(
                            type="fix",
                            condition=f"CTR dropped {abs(ctr_drop):.1f}% vs previous week",
                            recommendation="Significant CTR decline. Creative fatigue likely. Test new hooks, angles, or formats.",
                            priority="high",
                            metrics=metrics,
                            ad_identifiers=ad_info
                        ))

            # Check for low CTR
            if ctr < self.CTR_HEALTHY_THRESHOLD:
                insights.append(InsightRecommendation(
                    type="fix",
                    condition=f"Low CTR (current: {ctr:.2f}%)",
                    recommendation="CTR below benchmark. Review creative thumb-stopping power, headline, and targeting relevance.",
                    priority="medium",
                    metrics=metrics,
                    ad_identifiers=ad_info
                ))

            # Check for healthy CTR
            elif ctr >= 2.0:  # Strong CTR
                insights.append(InsightRecommendation(
                    type="keep",
                    condition=f"Strong CTR (current: {ctr:.2f}%)",
                    recommendation="Excellent ad engagement. Continue monitoring and consider similar creative angles.",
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
