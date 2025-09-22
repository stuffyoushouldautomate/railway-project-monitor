import asyncio
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import json

from .railway_service import RailwayService
from .ai_service import AIService
from models.database import DatabaseManager

logger = logging.getLogger(__name__)

class MonitoringService:
    def __init__(self):
        self.railway_service = RailwayService()
        self.ai_service = AIService()
        self.db_manager = DatabaseManager()
        self.monitoring_tasks = {}
        self.background_task = None
        self.is_running = False
    
    async def start_monitoring(self, project_id: str):
        """Start monitoring a specific project"""
        if project_id in self.monitoring_tasks:
            logger.info(f"Monitoring already active for project {project_id}")
            return
        
        # Create monitoring task
        task = asyncio.create_task(self._monitor_project(project_id))
        self.monitoring_tasks[project_id] = task
        logger.info(f"Started monitoring for project {project_id}")
    
    async def stop_monitoring(self, project_id: str):
        """Stop monitoring a specific project"""
        if project_id in self.monitoring_tasks:
            task = self.monitoring_tasks[project_id]
            task.cancel()
            del self.monitoring_tasks[project_id]
            logger.info(f"Stopped monitoring for project {project_id}")
    
    async def start_background_monitoring(self):
        """Start background monitoring for all projects"""
        if self.is_running:
            return
        
        self.is_running = True
        self.background_task = asyncio.create_task(self._background_monitor())
        logger.info("Started background monitoring")
    
    async def stop_background_monitoring(self):
        """Stop background monitoring"""
        if not self.is_running:
            return
        
        self.is_running = False
        if self.background_task:
            self.background_task.cancel()
            try:
                await self.background_task
            except asyncio.CancelledError:
                pass
        
        # Stop all project monitoring tasks
        for project_id in list(self.monitoring_tasks.keys()):
            await self.stop_monitoring(project_id)
        
        logger.info("Stopped background monitoring")
    
    async def get_project_metrics(
        self,
        project_id: str,
        hours: int = 24
    ) -> Dict[str, Any]:
        """Get monitoring metrics for a project"""
        try:
            # Get metrics from Railway
            railway_metrics = await self.railway_service.get_project_metrics(
                project_id, hours=hours
            )
            
            # Get stored metrics from database
            db_metrics = await self.db_manager.get_project_metrics(project_id, hours)
            
            # Combine metrics
            combined_metrics = {
                "project_id": project_id,
                "time_range": f"{hours} hours",
                "railway_metrics": railway_metrics,
                "stored_metrics": db_metrics,
                "summary": self._generate_metrics_summary(railway_metrics, db_metrics)
            }
            
            return combined_metrics
            
        except Exception as e:
            logger.error(f"Error getting project metrics {project_id}: {str(e)}")
            return {"error": str(e)}
    
    async def _monitor_project(self, project_id: str):
        """Monitor a specific project continuously"""
        logger.info(f"Starting continuous monitoring for project {project_id}")
        
        while True:
            try:
                # Get project info
                project = await self.db_manager.get_project(project_id)
                if not project:
                    logger.error(f"Project {project_id} not found in database")
                    break
                
                # Check project status
                status = await self.railway_service.get_project_status(project_id)
                
                # Get recent logs
                logs = await self.railway_service.get_project_logs(project_id, limit=50)
                
                # Analyze logs for issues
                if logs:
                    log_analysis = await self.ai_service.analyze_logs(
                        [log.get("message", "") for log in logs],
                        {
                            "project_id": project_id,
                            "project_name": project["name"],
                            "monitoring_config": project.get("monitoring_config", {})
                        }
                    )
                    
                    # Create insight if significant issues found
                    if log_analysis.get("severity") in ["High", "Critical"]:
                        await self._create_insight_from_analysis(
                            project_id, log_analysis, "log_analysis"
                        )
                
                # Check for status changes
                await self._check_status_changes(project_id, status)
                
                # Store metrics
                await self._store_metrics(project_id, status, logs)
                
                # Wait before next check
                await asyncio.sleep(300)  # Check every 5 minutes
                
            except asyncio.CancelledError:
                logger.info(f"Monitoring cancelled for project {project_id}")
                break
            except Exception as e:
                logger.error(f"Error monitoring project {project_id}: {str(e)}")
                await asyncio.sleep(60)  # Wait 1 minute before retry
    
    async def _background_monitor(self):
        """Background monitoring task"""
        logger.info("Starting background monitoring task")
        
        while self.is_running:
            try:
                # Get all monitored projects
                projects = await self.db_manager.get_projects()
                
                for project in projects:
                    project_id = project["id"]
                    
                    # Start monitoring if not already active
                    if project_id not in self.monitoring_tasks:
                        await self.start_monitoring(project_id)
                
                # Wait before next cycle
                await asyncio.sleep(60)  # Check every minute
                
            except asyncio.CancelledError:
                logger.info("Background monitoring cancelled")
                break
            except Exception as e:
                logger.error(f"Error in background monitoring: {str(e)}")
                await asyncio.sleep(60)
    
    async def _check_status_changes(self, project_id: str, current_status: Dict[str, Any]):
        """Check for status changes and create alerts"""
        try:
            # Get previous status from database
            previous_status = await self.db_manager.get_project_status(project_id)
            
            if previous_status:
                # Compare statuses
                if previous_status.get("status") != current_status.get("status"):
                    # Status changed, create alert
                    alert_data = {
                        "project_id": project_id,
                        "type": "status_change",
                        "title": f"Project Status Changed",
                        "message": f"Status changed from {previous_status.get('status')} to {current_status.get('status')}",
                        "severity": "medium",
                        "data": {
                            "previous_status": previous_status,
                            "current_status": current_status
                        }
                    }
                    
                    await self.db_manager.create_alert(alert_data)
                    logger.info(f"Status change alert created for project {project_id}")
            
            # Update stored status
            await self.db_manager.update_project_status(project_id, current_status)
            
        except Exception as e:
            logger.error(f"Error checking status changes for project {project_id}: {str(e)}")
    
    async def _create_insight_from_analysis(
        self,
        project_id: str,
        analysis: Dict[str, Any],
        analysis_type: str
    ):
        """Create insight from AI analysis"""
        try:
            insight_data = {
                "project_id": project_id,
                "title": analysis.get("summary", "Log Analysis"),
                "content": json.dumps(analysis, indent=2),
                "insight_type": analysis.get("severity", "info").lower(),
                "confidence": 0.8,
                "action_items": analysis.get("recommendations", []),
                "created_at": datetime.utcnow()
            }
            
            await self.db_manager.create_insight(insight_data)
            logger.info(f"Insight created for project {project_id} from {analysis_type}")
            
        except Exception as e:
            logger.error(f"Error creating insight for project {project_id}: {str(e)}")
    
    async def _store_metrics(
        self,
        project_id: str,
        status: Dict[str, Any],
        logs: List[Dict[str, Any]]
    ):
        """Store monitoring metrics"""
        try:
            # Calculate metrics from logs
            error_count = sum(1 for log in logs if log.get("level") == "ERROR")
            warning_count = sum(1 for log in logs if log.get("level") == "WARN")
            
            metrics_data = {
                "project_id": project_id,
                "timestamp": datetime.utcnow(),
                "status": status.get("status", "unknown"),
                "error_count": error_count,
                "warning_count": warning_count,
                "log_count": len(logs),
                "services": status.get("services", []),
                "raw_data": {
                    "status": status,
                    "log_sample": logs[-10:] if logs else []  # Store last 10 logs
                }
            }
            
            await self.db_manager.store_metrics(metrics_data)
            
        except Exception as e:
            logger.error(f"Error storing metrics for project {project_id}: {str(e)}")
    
    def _generate_metrics_summary(
        self,
        railway_metrics: Dict[str, Any],
        db_metrics: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Generate summary of metrics"""
        summary = {
            "total_checks": len(db_metrics),
            "avg_error_rate": 0,
            "status_trend": "stable",
            "last_24h_errors": 0
        }
        
        if db_metrics:
            # Calculate average error rate
            total_errors = sum(metric.get("error_count", 0) for metric in db_metrics)
            summary["avg_error_rate"] = total_errors / len(db_metrics)
            summary["last_24h_errors"] = total_errors
            
            # Determine status trend
            recent_statuses = [metric.get("status") for metric in db_metrics[-5:]]
            if all(status == "healthy" for status in recent_statuses):
                summary["status_trend"] = "improving"
            elif any(status == "failed" for status in recent_statuses):
                summary["status_trend"] = "degrading"
        
        return summary
    
    async def schedule_followup(self, insight_id: str, delay_minutes: int):
        """Schedule a follow-up check for an insight"""
        await asyncio.sleep(delay_minutes * 60)
        
        try:
            # Get the insight
            insight = await self.db_manager.get_insight(insight_id)
            if not insight:
                return
            
            # Check if the issue still exists
            project_id = insight["project_id"]
            status = await self.railway_service.get_project_status(project_id)
            
            # Create follow-up insight
            followup_data = {
                "project_id": project_id,
                "title": f"Follow-up: {insight['title']}",
                "content": f"Follow-up check for previous insight. Current status: {status.get('status', 'unknown')}",
                "insight_type": "followup",
                "confidence": 0.6,
                "action_items": [],
                "created_at": datetime.utcnow()
            }
            
            await self.db_manager.create_insight(followup_data)
            logger.info(f"Follow-up insight created for project {project_id}")
            
        except Exception as e:
            logger.error(f"Error in follow-up for insight {insight_id}: {str(e)}")
