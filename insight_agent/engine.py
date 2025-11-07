"""Main InsightAgent Engine."""

import os
from typing import Optional
import pandas as pd
from langchain_openai import ChatOpenAI

from .models import AnalysisRequest, AnalysisResponse
from .graph import create_analysis_graph


class InsightEngine:
    """Main engine for marketing insights analysis."""

    def __init__(
        self,
        openai_api_key: Optional[str] = None,
        model: str = "gpt-4o-mini",
        enable_llm: bool = True
    ):
        """
        Initialize InsightAgent Engine.

        Args:
            openai_api_key: OpenAI API key (or set OPENAI_API_KEY env var)
            model: OpenAI model to use
            enable_llm: Whether to enable LLM for advanced column identification
        """
        self.llm_client = None

        if enable_llm:
            api_key = openai_api_key or os.getenv("OPENAI_API_KEY")
            if api_key:
                self.llm_client = ChatOpenAI(
                    model=model,
                    api_key=api_key,
                    temperature=0
                )

        self.graph = create_analysis_graph(llm_client=self.llm_client)

    def analyze(self, request: AnalysisRequest) -> AnalysisResponse:
        """
        Analyze marketing data and return insights.

        Args:
            request: AnalysisRequest with data and configuration

        Returns:
            AnalysisResponse with insights and metadata
        """
        # Convert data to DataFrame
        df = pd.DataFrame(request.data)

        # Apply custom column mapping if provided
        if request.column_mapping:
            df = df.rename(columns=request.column_mapping)

        # Initialize state
        initial_state = {
            "data": df,
            "column_mapping": {},
            "analysis_types": request.analysis_types,
            "insights": [],
            "agent_trace": [],
            "error": ""
        }

        # Run the graph
        result = self.graph.invoke(initial_state)

        # Build summary
        summary = {
            "total_insights": len(result["insights"]),
            "by_type": {},
            "by_priority": {},
            "columns_identified": len(result["column_mapping"])
        }

        for insight in result["insights"]:
            # Count by type
            summary["by_type"][insight.type] = summary["by_type"].get(insight.type, 0) + 1
            # Count by priority
            summary["by_priority"][insight.priority] = summary["by_priority"].get(insight.priority, 0) + 1

        # Build metadata
        metadata = {
            "column_mapping": result["column_mapping"],
            "analysis_types_executed": request.analysis_types,
            "llm_enabled": self.llm_client is not None
        }

        return AnalysisResponse(
            insights=result["insights"],
            summary=summary,
            metadata=metadata,
            agent_trace=result["agent_trace"]
        )

    def analyze_dict(self, data: dict) -> dict:
        """
        Convenience method for dict input/output.

        Args:
            data: Dictionary with 'data' key containing list of records

        Returns:
            Dictionary with analysis results
        """
        request = AnalysisRequest(**data)
        response = self.analyze(request)
        return response.model_dump()
