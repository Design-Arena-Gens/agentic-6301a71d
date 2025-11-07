"""Agent for conversion analysis."""

from typing import List, Dict
import pandas as pd
from .base import BaseAgent
from ..models import InsightRecommendation


class ConversionAnalyzerAgent(BaseAgent):
    """Analyzes conversion metrics (ATC to Purchase)."""

    ATC_PURCHASE_HEALTHY_THRESHOLD = 20.0  # 20%+ is healthy

    def analyze(self, df: pd.DataFrame, column_mapping: Dict[str, str]) -> List[InsightRecommendation]:
        """Analyze conversion rates and provide insights."""
        insights = []

        atc_purchase_col = self._get_column(df, column_mapping, "atc_purchase_percent")
        ctr_col = self._get_column(df, column_mapping, "ctr")
        adds_to_cart_col = self._get_column(df, column_mapping, "adds_to_cart")
        purchases_col = self._get_column(df, column_mapping, "purchases")

        # Calculate ATC to Purchase if not provided
        if atc_purchase_col is None and adds_to_cart_col is not None and purchases_col is not None:
            df_copy = df.copy()
            df_copy['calculated_atc_purchase'] = (
                df_copy[purchases_col.name] / df_copy[adds_to_cart_col.name] * 100
            ).fillna(0)
            atc_purchase_col = df_copy['calculated_atc_purchase']

        if atc_purchase_col is None:
            return insights

        for idx, row in df.iterrows():
            atc_purchase = row.get(atc_purchase_col.name) if hasattr(atc_purchase_col, 'name') and atc_purchase_col.name in row else atc_purchase_col.iloc[idx]
            ctr = row.get(ctr_col.name) if ctr_col is not None and ctr_col.name in row else None

            if pd.isna(atc_purchase) or atc_purchase is None:
                continue

            ad_info = self._extract_ad_info(row, column_mapping)
            metrics = {"atc_purchase_percent": float(atc_purchase)}

            if ctr is not None and not pd.isna(ctr):
                metrics["ctr"] = float(ctr)

            # CTR healthy but poor conversion
            if ctr is not None and ctr >= 1.0 and atc_purchase < self.ATC_PURCHASE_HEALTHY_THRESHOLD:
                insights.append(InsightRecommendation(
                    type="fix",
                    condition=f"CTR healthy ({ctr:.2f}%) but ATC→Purchase poor ({atc_purchase:.1f}%)",
                    recommendation="Audit landing page, checkout flow, pricing, and product-market fit. Traffic quality is good but conversion is weak.",
                    priority="high",
                    metrics=metrics,
                    ad_identifiers=ad_info
                ))

            # Low conversion rate
            elif atc_purchase < self.ATC_PURCHASE_HEALTHY_THRESHOLD:
                insights.append(InsightRecommendation(
                    type="fix",
                    condition=f"Low ATC→Purchase rate ({atc_purchase:.1f}%)",
                    recommendation="Review checkout friction, shipping costs, trust signals, and payment options. Consider exit-intent offers.",
                    priority="medium",
                    metrics=metrics,
                    ad_identifiers=ad_info
                ))

            # Excellent conversion
            elif atc_purchase >= 30.0:
                insights.append(InsightRecommendation(
                    type="keep",
                    condition=f"Excellent ATC→Purchase rate ({atc_purchase:.1f}%)",
                    recommendation="Outstanding conversion funnel. Maintain current landing page and checkout experience.",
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
