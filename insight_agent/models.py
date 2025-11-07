"""Pydantic models for InsightAgent Engine."""

from typing import List, Dict, Any, Optional, Literal
from pydantic import BaseModel, Field, field_validator


class AdMetrics(BaseModel):
    """Individual ad performance metrics."""

    campaign_name: Optional[str] = None
    ad_set_name: Optional[str] = None
    ad_name: Optional[str] = None
    ad_id: Optional[str] = None
    spend: Optional[float] = None
    impressions: Optional[int] = None
    clicks: Optional[int] = None
    ctr_percent: Optional[float] = Field(None, alias="CTR %")
    frequency: Optional[float] = None
    roas: Optional[float] = Field(None, alias="ROAS")
    purchases: Optional[int] = None
    purchase_value: Optional[float] = None
    adds_to_cart: Optional[int] = None
    atc_purchase_percent: Optional[float] = Field(None, alias="ATC→Purchase %")
    ctr_7d_percent: Optional[float] = Field(None, alias="CTR 7d %")
    ctr_prev7_percent: Optional[float] = Field(None, alias="CTR prev7 %")
    ctr_drop_vs_prev7_percent: Optional[float] = Field(None, alias="CTR drop vs prev7 %")

    class Config:
        populate_by_name = True


class InsightRecommendation(BaseModel):
    """A single insight recommendation."""

    type: Literal["pause", "fix", "test", "keep"]
    condition: str = Field(..., description="The condition that triggered this insight")
    recommendation: str = Field(..., description="Actionable recommendation")
    priority: Literal["high", "medium", "low"]
    metrics: Dict[str, Any] = Field(default_factory=dict, description="Relevant metrics")
    ad_identifiers: Dict[str, str] = Field(default_factory=dict, description="Ad identification info")


class AnalysisRequest(BaseModel):
    """Request for marketing analysis."""

    data: List[Dict[str, Any]] = Field(..., description="Raw marketing data with flexible column names")
    column_mapping: Optional[Dict[str, str]] = Field(
        None,
        description="Optional mapping from your column names to standard names"
    )
    analysis_types: List[str] = Field(
        default=["roas", "ctr", "conversion", "frequency"],
        description="Types of analysis to perform"
    )

    @field_validator("data")
    @classmethod
    def validate_data_not_empty(cls, v):
        if not v:
            raise ValueError("Data cannot be empty")
        return v


class AnalysisResponse(BaseModel):
    """Response from marketing analysis."""

    insights: List[InsightRecommendation]
    summary: Dict[str, Any] = Field(default_factory=dict)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    agent_trace: Optional[List[Dict[str, Any]]] = Field(
        None,
        description="Trace of agent execution for debugging"
    )


class ColumnIdentification(BaseModel):
    """Identified columns from semantic analysis."""

    original_name: str
    mapped_name: str
    confidence: float
    data_type: str
