"""LangGraph orchestration for agent workflow."""

from typing import TypedDict, List, Annotated, Dict, Any
import operator
from langgraph.graph import StateGraph, END
import pandas as pd

from .agents import (
    ColumnIdentifierAgent,
    ROASAnalyzerAgent,
    CTRAnalyzerAgent,
    ConversionAnalyzerAgent,
    FrequencyAnalyzerAgent,
)
from .models import InsightRecommendation


class AgentState(TypedDict):
    """State shared across all agents in the graph."""

    data: pd.DataFrame
    column_mapping: Dict[str, str]
    analysis_types: List[str]
    insights: Annotated[List[InsightRecommendation], operator.add]
    agent_trace: Annotated[List[Dict[str, Any]], operator.add]
    error: str


def create_analysis_graph(llm_client=None):
    """
    Create the LangGraph workflow for analysis.

    Args:
        llm_client: Optional LLM client for advanced column identification

    Returns:
        Compiled LangGraph workflow
    """

    # Initialize agents
    column_identifier = ColumnIdentifierAgent(llm_client=llm_client)
    roas_analyzer = ROASAnalyzerAgent(llm_client=llm_client)
    ctr_analyzer = CTRAnalyzerAgent(llm_client=llm_client)
    conversion_analyzer = ConversionAnalyzerAgent(llm_client=llm_client)
    frequency_analyzer = FrequencyAnalyzerAgent(llm_client=llm_client)

    # Define node functions
    def identify_columns_node(state: AgentState) -> AgentState:
        """Identify columns from data."""
        try:
            df = state["data"]
            column_mapping = column_identifier.identify_columns(df)

            state["column_mapping"] = column_mapping
            state["agent_trace"].append({
                "agent": "ColumnIdentifier",
                "status": "success",
                "columns_identified": len(column_mapping)
            })
        except Exception as e:
            state["error"] = f"Column identification failed: {str(e)}"
            state["agent_trace"].append({
                "agent": "ColumnIdentifier",
                "status": "error",
                "error": str(e)
            })

        return state

    def analyze_roas_node(state: AgentState) -> AgentState:
        """Analyze ROAS metrics."""
        if "roas" not in state["analysis_types"]:
            return state

        try:
            insights = roas_analyzer.analyze(state["data"], state["column_mapping"])
            state["insights"].extend(insights)
            state["agent_trace"].append({
                "agent": "ROASAnalyzer",
                "status": "success",
                "insights_count": len(insights)
            })
        except Exception as e:
            state["agent_trace"].append({
                "agent": "ROASAnalyzer",
                "status": "error",
                "error": str(e)
            })

        return state

    def analyze_ctr_node(state: AgentState) -> AgentState:
        """Analyze CTR metrics."""
        if "ctr" not in state["analysis_types"]:
            return state

        try:
            insights = ctr_analyzer.analyze(state["data"], state["column_mapping"])
            state["insights"].extend(insights)
            state["agent_trace"].append({
                "agent": "CTRAnalyzer",
                "status": "success",
                "insights_count": len(insights)
            })
        except Exception as e:
            state["agent_trace"].append({
                "agent": "CTRAnalyzer",
                "status": "error",
                "error": str(e)
            })

        return state

    def analyze_conversion_node(state: AgentState) -> AgentState:
        """Analyze conversion metrics."""
        if "conversion" not in state["analysis_types"]:
            return state

        try:
            insights = conversion_analyzer.analyze(state["data"], state["column_mapping"])
            state["insights"].extend(insights)
            state["agent_trace"].append({
                "agent": "ConversionAnalyzer",
                "status": "success",
                "insights_count": len(insights)
            })
        except Exception as e:
            state["agent_trace"].append({
                "agent": "ConversionAnalyzer",
                "status": "error",
                "error": str(e)
            })

        return state

    def analyze_frequency_node(state: AgentState) -> AgentState:
        """Analyze frequency metrics."""
        if "frequency" not in state["analysis_types"]:
            return state

        try:
            insights = frequency_analyzer.analyze(state["data"], state["column_mapping"])
            state["insights"].extend(insights)
            state["agent_trace"].append({
                "agent": "FrequencyAnalyzer",
                "status": "success",
                "insights_count": len(insights)
            })
        except Exception as e:
            state["agent_trace"].append({
                "agent": "FrequencyAnalyzer",
                "status": "error",
                "error": str(e)
            })

        return state

    # Build the graph
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("identify_columns", identify_columns_node)
    workflow.add_node("analyze_roas", analyze_roas_node)
    workflow.add_node("analyze_ctr", analyze_ctr_node)
    workflow.add_node("analyze_conversion", analyze_conversion_node)
    workflow.add_node("analyze_frequency", analyze_frequency_node)

    # Define the flow
    workflow.set_entry_point("identify_columns")
    workflow.add_edge("identify_columns", "analyze_roas")
    workflow.add_edge("analyze_roas", "analyze_ctr")
    workflow.add_edge("analyze_ctr", "analyze_conversion")
    workflow.add_edge("analyze_conversion", "analyze_frequency")
    workflow.add_edge("analyze_frequency", END)

    return workflow.compile()
