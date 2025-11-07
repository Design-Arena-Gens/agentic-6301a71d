"""Agent for semantic column identification."""

import re
from typing import Dict, List, Any
import pandas as pd
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage
from ..models import ColumnIdentification


class ColumnIdentifierAgent:
    """Identifies and maps column names semantically."""

    STANDARD_COLUMNS = {
        "campaign_name": ["campaign name", "campaign", "campaign_name", "campaignname"],
        "ad_set_name": ["ad set name", "adset name", "ad_set_name", "adsetname", "adset"],
        "ad_name": ["ad name", "ad_name", "adname", "creative name"],
        "ad_id": ["ad id", "ad_id", "adid", "creative id"],
        "spend": ["spend", "cost", "amount spent", "spend_usd"],
        "impressions": ["impressions", "impr", "impression", "views"],
        "clicks": ["clicks", "click", "link clicks", "link_clicks"],
        "ctr": ["ctr", "ctr %", "ctr_percent", "click through rate", "clickthrough rate"],
        "frequency": ["frequency", "freq", "avg frequency"],
        "roas": ["roas", "return on ad spend", "return_on_ad_spend"],
        "purchases": ["purchases", "purchase", "conversions", "orders"],
        "purchase_value": ["purchase value", "purchase_value", "revenue", "conversion value"],
        "adds_to_cart": ["adds to cart", "add to cart", "atc", "cart additions"],
        "atc_purchase_percent": ["atc→purchase %", "atc to purchase", "cart to purchase", "atc_purchase_rate"],
        "ctr_7d": ["ctr 7d %", "ctr_7d", "ctr 7 day", "ctr_7day"],
        "ctr_prev7": ["ctr prev7 %", "ctr_prev7", "previous ctr", "ctr_previous_7d"],
        "ctr_drop": ["ctr drop vs prev7 %", "ctr_drop", "ctr decline", "ctr_change"],
    }

    def __init__(self, llm_client=None):
        """Initialize column identifier agent."""
        self.llm_client = llm_client
        self.use_llm = llm_client is not None

    def identify_columns(self, df: pd.DataFrame) -> Dict[str, str]:
        """
        Identify and map DataFrame columns to standard names.

        Args:
            df: DataFrame with unknown column structure

        Returns:
            Dictionary mapping standard names to actual column names
        """
        mapping = {}

        # First pass: rule-based matching
        for standard_name, variants in self.STANDARD_COLUMNS.items():
            mapping[standard_name] = self._match_column_fuzzy(df.columns.tolist(), variants)

        # Second pass: LLM-based matching for unmatched columns (if LLM available)
        if self.use_llm:
            unmapped_columns = [col for col in df.columns if col not in mapping.values()]
            if unmapped_columns:
                llm_mappings = self._llm_identify_columns(unmapped_columns)
                mapping.update(llm_mappings)

        # Remove None values
        mapping = {k: v for k, v in mapping.items() if v is not None}

        return mapping

    def _match_column_fuzzy(self, actual_columns: List[str], variants: List[str]) -> str:
        """Fuzzy match column name against variants."""
        # Exact match (case-insensitive)
        for col in actual_columns:
            col_lower = col.lower().strip()
            if col_lower in variants:
                return col

        # Partial match
        for col in actual_columns:
            col_lower = col.lower().strip()
            for variant in variants:
                if variant in col_lower or col_lower in variant:
                    return col

        # Fuzzy match using Levenshtein-like approach
        for col in actual_columns:
            col_normalized = re.sub(r'[^a-z0-9]', '', col.lower())
            for variant in variants:
                variant_normalized = re.sub(r'[^a-z0-9]', '', variant.lower())
                if self._similarity_score(col_normalized, variant_normalized) > 0.8:
                    return col

        return None

    def _similarity_score(self, s1: str, s2: str) -> float:
        """Calculate similarity score between two strings."""
        if not s1 or not s2:
            return 0.0

        # Simple character overlap ratio
        s1_chars = set(s1)
        s2_chars = set(s2)
        overlap = len(s1_chars & s2_chars)
        total = len(s1_chars | s2_chars)

        return overlap / total if total > 0 else 0.0

    def _llm_identify_columns(self, unmapped_columns: List[str]) -> Dict[str, str]:
        """Use LLM to identify unmapped columns."""
        if not self.llm_client:
            return {}

        system_prompt = """You are a data column identification expert.
Given a list of column names from marketing data, identify which standard metric each represents.

Standard metrics: campaign_name, ad_set_name, ad_name, ad_id, spend, impressions, clicks,
ctr, frequency, roas, purchases, purchase_value, adds_to_cart, atc_purchase_percent,
ctr_7d, ctr_prev7, ctr_drop

Return ONLY a JSON object mapping standard names to actual column names.
Example: {"roas": "Return on Ad Spend", "spend": "Amount ($)"}
"""

        user_prompt = f"Columns to identify: {', '.join(unmapped_columns)}"

        try:
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            response = self.llm_client.invoke(messages)

            # Parse response (simplified - would need proper JSON extraction)
            import json
            result = json.loads(response.content)
            return result
        except Exception as e:
            print(f"LLM column identification failed: {e}")
            return {}
