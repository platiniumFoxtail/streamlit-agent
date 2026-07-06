"""
FastAPI Backend for AI Community Support Navigator.

Provides REST API endpoints for the multi-agent community resource system.
All operations are local — no external API keys required.

Endpoints:
    POST /query     - Submit a user query and get recommendations
    GET  /status    - Check agent pipeline status
    GET  /resources - Browse all resources with optional filters
    GET  /report    - Get the latest generated report
    GET  /health    - Health check endpoint
"""

import sys
import os
import json
import logging
from typing import Optional
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from agents.coordinator import CoordinatorAgent
from mcp_server.tools import (
    search_resources,
    filter_city,
    filter_category,
    list_categories,
    validate_text_input,
    MAX_QUERY_LENGTH,
)

# ============================================================
# LOGGING SETUP
# ============================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("api")

# ============================================================
# APP INITIALIZATION
# ============================================================

app = FastAPI(
    title="AI Community Support Navigator API",
    description=(
        "Multi-agent AI system that helps users discover community resources. "
        "Built for the Kaggle x Google AI Agents Capstone (Agents for Good track). "
        "Fully offline — no external API keys required."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global coordinator instance
coordinator: Optional[CoordinatorAgent] = None
last_result: Optional[dict] = None


def get_coordinator() -> CoordinatorAgent:
    """Get or create the coordinator agent instance."""
    global coordinator
    if coordinator is None:
        coordinator = CoordinatorAgent()
        logger.info("Coordinator agent initialized")
    return coordinator


# ============================================================
# REQUEST / RESPONSE MODELS
# ============================================================

class QueryRequest(BaseModel):
    """Request model for the /query endpoint."""
    query: str = Field(
        ...,
        min_length=3,
        max_length=500,
        description="Natural language query describing the user's needs",
        examples=["I need food assistance in Chicago"],
    )


class QueryResponse(BaseModel):
    """Response model for the /query endpoint."""
    status: str
    user_request: str
    intent: Optional[dict] = None
    recommendations: list = []
    search_count: int = 0
    report_markdown: Optional[str] = None
    timeline: list = []
    duration_ms: float = 0
    errors: list = []


class HealthResponse(BaseModel):
    """Response model for the /health endpoint."""
    status: str
    service: str
    version: str
    agents: list
    dataset_loaded: bool
    total_resources: int


# ============================================================
# ENDPOINTS
# ============================================================

@app.post("/query", response_model=QueryResponse)
async def submit_query(request: QueryRequest):
    """
    Submit a natural language query to the multi-agent pipeline.
    
    The coordinator agent will:
    1. Analyze the user's intent
    2. Search for matching resources
    3. Score and rank results
    4. Generate guidance and reasoning
    5. Produce downloadable reports
    
    Example queries:
    - "I lost my job and need food and rent assistance in Chicago"
    - "I need mental health support in New York"
    - "Emergency shelter needed in Houston"
    """
    global last_result

    try:
        # Validate input
        query = validate_text_input(request.query, "query", MAX_QUERY_LENGTH)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    try:
        agent = get_coordinator()
        result = agent.run(query)
        last_result = result

        # Extract markdown report content
        report_md = None
        reports = result.get("reports", {})
        if isinstance(reports, dict) and "markdown" in reports:
            report_md = reports["markdown"].get("content")

        return QueryResponse(
            status=result.get("status", "unknown"),
            user_request=result.get("user_request", query),
            intent=result.get("intent"),
            recommendations=result.get("recommendations", []),
            search_count=result.get("search_count", 0),
            report_markdown=report_md,
            timeline=result.get("timeline", []),
            duration_ms=result.get("duration_ms", 0),
            errors=result.get("errors", []),
        )

    except Exception as e:
        logger.error(f"Query processing error: {e}")
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")


@app.get("/status")
async def get_status():
    """
    Get the current status of the agent pipeline.
    Returns the workflow status of all agents from the last run.
    """
    if coordinator is None:
        return {
            "status": "idle",
            "message": "No query has been processed yet",
            "workflow_status": {},
        }

    try:
        snapshot = coordinator.get_memory_snapshot()
        return {
            "status": "ready",
            "workflow_status": snapshot.get("workflow_status", {}),
            "last_request": snapshot.get("user_request"),
            "recommendation_count": len(snapshot.get("recommendations", [])),
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


@app.get("/resources")
async def browse_resources(
    city: Optional[str] = Query(None, description="Filter by city name"),
    category: Optional[str] = Query(None, description="Filter by category"),
    query: Optional[str] = Query(None, description="Search by keyword"),
    limit: int = Query(20, ge=1, le=100, description="Maximum results"),
):
    """
    Browse the resource database with optional filters.
    No query processing — direct database access.
    """
    try:
        if query:
            result = search_resources(query=query, limit=limit)
        elif city and category:
            result = filter_category(category=category, city=city, limit=limit)
        elif city:
            result = filter_city(city=city, limit=limit)
        elif category:
            result = filter_category(category=category, limit=limit)
        else:
            # Return categories overview
            return list_categories()

        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/report")
async def get_report():
    """
    Get the latest generated report.
    Returns Markdown content from the most recent query.
    """
    if last_result is None:
        raise HTTPException(
            status_code=404,
            detail="No report available. Submit a query first via POST /query."
        )

    reports = last_result.get("reports", {})
    md_report = reports.get("markdown", {})

    return {
        "status": "available",
        "markdown_content": md_report.get("content", ""),
        "files": {
            "markdown": md_report.get("save_result", {}),
            "csv": reports.get("csv", {}).get("save_result", {}),
            "json": reports.get("json", {}).get("save_result", {}),
        },
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint.
    Verifies the service is running and dataset is loaded.
    """
    from mcp_server.tools import _load_resources

    resources = _load_resources()

    return HealthResponse(
        status="healthy",
        service="AI Community Support Navigator",
        version="1.0.0",
        agents=[
            "CoordinatorAgent",
            "IntentAnalysisAgent",
            "ResourceSearchAgent",
            "MatchingAgent",
            "GuidanceAgent",
            "ReportAgent",
        ],
        dataset_loaded=len(resources) > 0,
        total_resources=len(resources),
    )


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
