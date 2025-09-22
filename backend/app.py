from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import os
import asyncio
import logging
from datetime import datetime, timedelta
import json

from services.ai_service import AIService
from services.railway_service import RailwayService
from services.monitoring_service import MonitoringService
from models.database import DatabaseManager
from models.schemas import (
    ProjectCreate, ProjectResponse, InsightCreate, InsightResponse,
    APIConfig, MonitoringConfig, AlertResponse
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Railway Project Monitor",
    description="AI-powered Railway project monitoring and deployment assistant",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
ai_service = AIService()
railway_service = RailwayService()
monitoring_service = MonitoringService()
db_manager = DatabaseManager()

# Pydantic models for API
class HealthResponse(BaseModel):
    status: str
    timestamp: datetime
    services: Dict[str, str]

class ProjectStatus(BaseModel):
    project_id: str
    name: str
    status: str
    last_deployment: Optional[datetime]
    error_count: int
    response_time: Optional[float]

@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the main application"""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Railway Monitor</title>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
    </head>
    <body>
        <div id="root"></div>
        <script src="/static/js/main.js"></script>
    </body>
    </html>
    """

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        timestamp=datetime.utcnow(),
        services={
            "database": "connected" if await db_manager.test_connection() else "disconnected",
            "ai_service": "ready",
            "railway_service": "ready",
            "monitoring_service": "active"
        }
    )

@app.post("/api/projects", response_model=ProjectResponse)
async def create_project(project: ProjectCreate):
    """Add a new Railway project for monitoring"""
    try:
        # Validate Railway project access
        project_info = await railway_service.get_project_info(project.railway_project_id)
        
        # Create project in database
        db_project = await db_manager.create_project({
            "name": project.name,
            "railway_project_id": project.railway_project_id,
            "description": project.description,
            "monitoring_config": project.monitoring_config.dict(),
            "created_at": datetime.utcnow()
        })
        
        # Start monitoring
        await monitoring_service.start_monitoring(db_project["id"])
        
        return ProjectResponse(**db_project)
    except Exception as e:
        logger.error(f"Error creating project: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/projects", response_model=List[ProjectResponse])
async def get_projects():
    """Get all monitored projects"""
    try:
        projects = await db_manager.get_projects()
        return [ProjectResponse(**project) for project in projects]
    except Exception as e:
        logger.error(f"Error fetching projects: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/projects/{project_id}", response_model=ProjectResponse)
async def get_project(project_id: str):
    """Get specific project details"""
    try:
        project = await db_manager.get_project(project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        return ProjectResponse(**project)
    except Exception as e:
        logger.error(f"Error fetching project {project_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/projects/{project_id}/status", response_model=ProjectStatus)
async def get_project_status(project_id: str):
    """Get real-time project status"""
    try:
        project = await db_manager.get_project(project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        # Get Railway project status
        railway_status = await railway_service.get_project_status(project["railway_project_id"])
        
        # Get monitoring data
        monitoring_data = await monitoring_service.get_project_metrics(project_id)
        
        return ProjectStatus(
            project_id=project_id,
            name=project["name"],
            status=railway_status.get("status", "unknown"),
            last_deployment=railway_status.get("last_deployment"),
            error_count=monitoring_data.get("error_count", 0),
            response_time=monitoring_data.get("avg_response_time")
        )
    except Exception as e:
        logger.error(f"Error fetching project status {project_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/insights", response_model=InsightResponse)
async def create_insight(insight: InsightCreate, background_tasks: BackgroundTasks):
    """Create a new insight using AI analysis"""
    try:
        # Generate AI insight
        ai_insight = await ai_service.generate_insight(
            insight.project_id,
            insight.data_type,
            insight.data,
            insight.analysis_type
        )
        
        # Save to database
        db_insight = await db_manager.create_insight({
            "project_id": insight.project_id,
            "title": ai_insight["title"],
            "content": ai_insight["content"],
            "insight_type": ai_insight["type"],
            "confidence": ai_insight["confidence"],
            "action_items": ai_insight.get("action_items", []),
            "created_at": datetime.utcnow()
        })
        
        # Schedule follow-up if needed
        if ai_insight.get("requires_followup"):
            background_tasks.add_task(
                monitoring_service.schedule_followup,
                db_insight["id"],
                ai_insight["followup_delay"]
            )
        
        return InsightResponse(**db_insight)
    except Exception as e:
        logger.error(f"Error creating insight: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/insights", response_model=List[InsightResponse])
async def get_insights(project_id: Optional[str] = None, limit: int = 50):
    """Get insights, optionally filtered by project"""
    try:
        insights = await db_manager.get_insights(project_id, limit)
        return [InsightResponse(**insight) for insight in insights]
    except Exception as e:
        logger.error(f"Error fetching insights: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/alerts", response_model=List[AlertResponse])
async def get_alerts(active_only: bool = True):
    """Get active alerts"""
    try:
        alerts = await db_manager.get_alerts(active_only)
        return [AlertResponse(**alert) for alert in alerts]
    except Exception as e:
        logger.error(f"Error fetching alerts: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/analyze-deployment")
async def analyze_deployment(
    railway_project_id: str,
    github_repo: str,
    environment_vars: Dict[str, str]
):
    """Analyze a Railway project for deployment issues"""
    try:
        analysis = await railway_service.analyze_project_setup(
            railway_project_id,
            github_repo,
            environment_vars
        )
        
        # Generate AI recommendations
        recommendations = await ai_service.generate_deployment_recommendations(
            analysis
        )
        
        return {
            "analysis": analysis,
            "recommendations": recommendations,
            "status": "success"
        }
    except Exception as e:
        logger.error(f"Error analyzing deployment: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/monitoring/start/{project_id}")
async def start_monitoring(project_id: str):
    """Start monitoring a project"""
    try:
        await monitoring_service.start_monitoring(project_id)
        return {"status": "success", "message": "Monitoring started"}
    except Exception as e:
        logger.error(f"Error starting monitoring: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/monitoring/stop/{project_id}")
async def stop_monitoring(project_id: str):
    """Stop monitoring a project"""
    try:
        await monitoring_service.stop_monitoring(project_id)
        return {"status": "success", "message": "Monitoring stopped"}
    except Exception as e:
        logger.error(f"Error stopping monitoring: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/monitoring/metrics/{project_id}")
async def get_monitoring_metrics(project_id: str, hours: int = 24):
    """Get monitoring metrics for a project"""
    try:
        metrics = await monitoring_service.get_project_metrics(project_id, hours)
        return metrics
    except Exception as e:
        logger.error(f"Error fetching metrics: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Background task for periodic monitoring
@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    await db_manager.initialize()
    await monitoring_service.start_background_monitoring()

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    await monitoring_service.stop_background_monitoring()
    await db_manager.close()

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
