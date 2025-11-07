"""FastAPI microservice for InsightAgent Engine."""

import os
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .engine import InsightEngine
from .models import AnalysisRequest, AnalysisResponse

# Initialize FastAPI app
app = FastAPI(
    title="InsightAgent Engine API",
    description="Headless Python library for advanced marketing analysis",
    version="0.1.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize engine
engine: Optional[InsightEngine] = None


@app.on_event("startup")
async def startup_event():
    """Initialize the engine on startup."""
    global engine

    openai_api_key = os.getenv("OPENAI_API_KEY")
    enable_llm = openai_api_key is not None

    engine = InsightEngine(
        openai_api_key=openai_api_key,
        enable_llm=enable_llm
    )


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "InsightAgent Engine API",
        "version": "0.1.0",
        "status": "running"
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "llm_enabled": engine.llm_client is not None if engine else False
    }


@app.post("/analyze", response_model=AnalysisResponse)
async def analyze(request: AnalysisRequest) -> AnalysisResponse:
    """
    Analyze marketing data and return insights.

    Args:
        request: AnalysisRequest with data and configuration

    Returns:
        AnalysisResponse with insights and metadata
    """
    if not engine:
        raise HTTPException(status_code=503, detail="Engine not initialized")

    try:
        response = engine.analyze(request)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@app.post("/analyze/dict")
async def analyze_dict(data: dict) -> dict:
    """
    Analyze marketing data with dict input/output.

    Args:
        data: Dictionary with 'data' key containing list of records

    Returns:
        Dictionary with analysis results
    """
    if not engine:
        raise HTTPException(status_code=503, detail="Engine not initialized")

    try:
        result = engine.analyze_dict(data)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
