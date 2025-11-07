"""Lightweight serverless version for Vercel."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Dict, Any

app = FastAPI(title="InsightAgent Engine - Serverless")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class SimpleAnalysisRequest(BaseModel):
    data: List[Dict[str, Any]]
    analysis_types: List[str] = ["roas", "ctr", "conversion", "frequency"]

@app.get("/")
def root():
    return {
        "name": "InsightAgent Engine API",
        "version": "0.1.0",
        "status": "running",
        "deployment": "vercel-serverless",
        "note": "Simplified version for serverless. Full LangGraph engine available via Docker."
    }

@app.get("/health")
def health():
    return {"status": "healthy", "mode": "serverless"}

@app.post("/analyze")
def analyze(request: SimpleAnalysisRequest):
    """Simplified analysis for serverless deployment."""
    insights = []

    for row in request.data:
        ad_name = row.get("Ad name") or row.get("ad_name") or "Unknown"
        campaign = row.get("Campaign name") or row.get("campaign_name") or "Unknown"

        # ROAS analysis
        roas = row.get("ROAS") or row.get("roas")
        if roas is not None:
            if roas < 1:
                insights.append({
                    "type": "pause",
                    "condition": f"ROAS below 1 (current: {roas:.2f})",
                    "recommendation": "Pause ad immediately. Not profitable. Review targeting, creative, and offer.",
                    "priority": "high",
                    "metrics": {"roas": float(roas)},
                    "ad_identifiers": {"ad_name": ad_name, "campaign_name": campaign}
                })
            elif 1 <= roas <= 2:
                insights.append({
                    "type": "test",
                    "condition": f"ROAS between 1-2 (current: {roas:.2f})",
                    "recommendation": "Test 2-3 new hooks/thumbnails; rotate in new ad; cap frequency. ROAS is marginal - creative refresh needed.",
                    "priority": "high",
                    "metrics": {"roas": float(roas)},
                    "ad_identifiers": {"ad_name": ad_name, "campaign_name": campaign}
                })
            elif 2 <= roas < 3:
                insights.append({
                    "type": "fix",
                    "condition": f"ROAS between 2-3 (current: {roas:.2f})",
                    "recommendation": "Good performance. Optimize targeting and test scaling. Monitor frequency.",
                    "priority": "medium",
                    "metrics": {"roas": float(roas)},
                    "ad_identifiers": {"ad_name": ad_name, "campaign_name": campaign}
                })
            elif roas >= 3:
                insights.append({
                    "type": "keep",
                    "condition": f"ROAS 3+ (current: {roas:.2f})",
                    "recommendation": "Excellent performance. Scale budget carefully while monitoring metrics.",
                    "priority": "low",
                    "metrics": {"roas": float(roas)},
                    "ad_identifiers": {"ad_name": ad_name, "campaign_name": campaign}
                })

        # CTR analysis
        ctr = row.get("CTR %") or row.get("CTR") or row.get("ctr")
        if ctr is not None:
            if ctr < 1.0:
                insights.append({
                    "type": "fix",
                    "condition": f"Low CTR (current: {ctr:.2f}%)",
                    "recommendation": "CTR below benchmark. Review creative thumb-stopping power, headline, and targeting relevance.",
                    "priority": "medium",
                    "metrics": {"ctr": float(ctr)},
                    "ad_identifiers": {"ad_name": ad_name, "campaign_name": campaign}
                })
            elif ctr >= 2.0:
                insights.append({
                    "type": "keep",
                    "condition": f"Strong CTR (current: {ctr:.2f}%)",
                    "recommendation": "Excellent ad engagement. Continue monitoring and consider similar creative angles.",
                    "priority": "low",
                    "metrics": {"ctr": float(ctr)},
                    "ad_identifiers": {"ad_name": ad_name, "campaign_name": campaign}
                })

        # Frequency analysis
        frequency = row.get("Frequency") or row.get("frequency")
        if frequency is not None:
            if frequency >= 5.0:
                insights.append({
                    "type": "pause",
                    "condition": f"Critical frequency ({frequency:.1f})",
                    "recommendation": "Severe ad fatigue. Pause ad immediately. Launch new creative.",
                    "priority": "high",
                    "metrics": {"frequency": float(frequency)},
                    "ad_identifiers": {"ad_name": ad_name, "campaign_name": campaign}
                })
            elif frequency >= 3.0:
                insights.append({
                    "type": "test",
                    "condition": f"Elevated frequency ({frequency:.1f})",
                    "recommendation": "Monitor for fatigue. Consider audience expansion or new creative variants.",
                    "priority": "medium",
                    "metrics": {"frequency": float(frequency)},
                    "ad_identifiers": {"ad_name": ad_name, "campaign_name": campaign}
                })

        # Conversion analysis
        atc_purchase = row.get("ATC→Purchase %") or row.get("atc_purchase_percent")
        if atc_purchase is not None and atc_purchase < 20:
            insights.append({
                "type": "fix",
                "condition": f"Low ATC→Purchase rate ({atc_purchase:.1f}%)",
                "recommendation": "Review checkout friction, shipping costs, trust signals, and payment options.",
                "priority": "medium" if ctr and ctr < 1.0 else "high",
                "metrics": {"atc_purchase_percent": float(atc_purchase)},
                "ad_identifiers": {"ad_name": ad_name, "campaign_name": campaign}
            })

    # Count by type and priority
    by_type = {}
    by_priority = {}
    for insight in insights:
        by_type[insight["type"]] = by_type.get(insight["type"], 0) + 1
        by_priority[insight["priority"]] = by_priority.get(insight["priority"], 0) + 1

    return JSONResponse({
        "insights": insights,
        "summary": {
            "total_insights": len(insights),
            "by_type": by_type,
            "by_priority": by_priority,
            "deployment": "vercel-serverless",
            "note": "Full LangGraph multi-agent engine available in Docker deployment"
        },
        "metadata": {
            "analysis_types_executed": request.analysis_types,
            "mode": "serverless-simplified"
        }
    })

# Export handler
handler = app
