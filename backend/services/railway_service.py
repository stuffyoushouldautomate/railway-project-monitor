import os
import httpx
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import json

logger = logging.getLogger(__name__)

class RailwayService:
    def __init__(self):
        self.api_base = "https://backboard.railway.app/v1"
        self.token = os.getenv("RAILWAY_TOKEN")
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        } if self.token else {}
    
    async def get_project_info(self, project_id: str) -> Dict[str, Any]:
        """Get Railway project information"""
        if not self.token:
            raise Exception("Railway token not configured")
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{self.api_base}/projects/{project_id}",
                    headers=self.headers
                )
                response.raise_for_status()
                return response.json()
            except httpx.HTTPError as e:
                logger.error(f"Error fetching Railway project {project_id}: {str(e)}")
                raise Exception(f"Failed to fetch Railway project: {str(e)}")
    
    async def get_project_status(self, project_id: str) -> Dict[str, Any]:
        """Get real-time project status"""
        if not self.token:
            raise Exception("Railway token not configured")
        
        async with httpx.AsyncClient() as client:
            try:
                # Get project services
                services_response = await client.get(
                    f"{self.api_base}/projects/{project_id}/services",
                    headers=self.headers
                )
                services_response.raise_for_status()
                services = services_response.json()
                
                # Get deployment status for each service
                status_info = {
                    "status": "unknown",
                    "last_deployment": None,
                    "services": []
                }
                
                for service in services:
                    try:
                        deployments_response = await client.get(
                            f"{self.api_base}/services/{service['id']}/deployments",
                            headers=self.headers,
                            params={"limit": 1}
                        )
                        deployments_response.raise_for_status()
                        deployments = deployments_response.json()
                        
                        if deployments:
                            latest_deployment = deployments[0]
                            status_info["services"].append({
                                "id": service["id"],
                                "name": service["name"],
                                "status": latest_deployment.get("status", "unknown"),
                                "last_deployment": latest_deployment.get("createdAt")
                            })
                            
                            # Set overall status based on latest deployment
                            if latest_deployment.get("status") == "SUCCESS":
                                status_info["status"] = "healthy"
                            elif latest_deployment.get("status") == "FAILED":
                                status_info["status"] = "failed"
                            elif latest_deployment.get("status") == "BUILDING":
                                status_info["status"] = "building"
                        
                        # Get the most recent deployment time
                        if deployments and not status_info["last_deployment"]:
                            status_info["last_deployment"] = deployments[0].get("createdAt")
                    
                    except httpx.HTTPError as e:
                        logger.warning(f"Error fetching service {service['id']} status: {str(e)}")
                
                return status_info
                
            except httpx.HTTPError as e:
                logger.error(f"Error fetching Railway project status {project_id}: {str(e)}")
                raise Exception(f"Failed to fetch project status: {str(e)}")
    
    async def get_project_logs(
        self,
        project_id: str,
        service_id: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Get project logs"""
        if not self.token:
            raise Exception("Railway token not configured")
        
        async with httpx.AsyncClient() as client:
            try:
                if service_id:
                    # Get logs for specific service
                    response = await client.get(
                        f"{self.api_base}/services/{service_id}/logs",
                        headers=self.headers,
                        params={"limit": limit}
                    )
                else:
                    # Get logs for all services in project
                    response = await client.get(
                        f"{self.api_base}/projects/{project_id}/logs",
                        headers=self.headers,
                        params={"limit": limit}
                    )
                
                response.raise_for_status()
                return response.json()
                
            except httpx.HTTPError as e:
                logger.error(f"Error fetching Railway logs: {str(e)}")
                raise Exception(f"Failed to fetch logs: {str(e)}")
    
    async def get_project_metrics(
        self,
        project_id: str,
        service_id: Optional[str] = None,
        hours: int = 24
    ) -> Dict[str, Any]:
        """Get project metrics"""
        if not self.token:
            raise Exception("Railway token not configured")
        
        async with httpx.AsyncClient() as client:
            try:
                # Get metrics for the specified time range
                end_time = datetime.utcnow()
                start_time = end_time.replace(hour=end_time.hour - hours)
                
                params = {
                    "start": start_time.isoformat(),
                    "end": end_time.isoformat()
                }
                
                if service_id:
                    response = await client.get(
                        f"{self.api_base}/services/{service_id}/metrics",
                        headers=self.headers,
                        params=params
                    )
                else:
                    response = await client.get(
                        f"{self.api_base}/projects/{project_id}/metrics",
                        headers=self.headers,
                        params=params
                    )
                
                response.raise_for_status()
                return response.json()
                
            except httpx.HTTPError as e:
                logger.error(f"Error fetching Railway metrics: {str(e)}")
                raise Exception(f"Failed to fetch metrics: {str(e)}")
    
    async def analyze_project_setup(
        self,
        project_id: str,
        github_repo: str,
        environment_vars: Dict[str, str]
    ) -> Dict[str, Any]:
        """Analyze project setup for potential issues"""
        analysis = {
            "project_id": project_id,
            "github_repo": github_repo,
            "environment_vars": environment_vars,
            "issues": [],
            "warnings": [],
            "recommendations": [],
            "status": "unknown"
        }
        
        try:
            # Get project info
            project_info = await self.get_project_info(project_id)
            analysis["project_info"] = project_info
            
            # Check for common issues
            await self._check_environment_variables(analysis)
            await self._check_service_configuration(analysis)
            await self._check_deployment_status(analysis)
            
            # Determine overall status
            if analysis["issues"]:
                analysis["status"] = "has_issues"
            elif analysis["warnings"]:
                analysis["status"] = "needs_config"
            else:
                analysis["status"] = "ready"
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing project setup: {str(e)}")
            analysis["issues"].append(f"Failed to analyze project: {str(e)}")
            analysis["status"] = "error"
            return analysis
    
    async def _check_environment_variables(self, analysis: Dict[str, Any]):
        """Check environment variables for common issues"""
        env_vars = analysis["environment_vars"]
        
        # Check for missing common variables
        common_vars = ["DATABASE_URL", "SECRET_KEY", "API_KEY"]
        for var in common_vars:
            if var not in env_vars:
                analysis["warnings"].append(f"Missing common environment variable: {var}")
        
        # Check for placeholder values
        placeholder_values = ["your_key_here", "change_me", "placeholder", "xxx"]
        for var, value in env_vars.items():
            if value.lower() in placeholder_values:
                analysis["issues"].append(f"Environment variable {var} has placeholder value: {value}")
        
        # Check for empty values
        for var, value in env_vars.items():
            if not value or value.strip() == "":
                analysis["issues"].append(f"Environment variable {var} is empty")
    
    async def _check_service_configuration(self, analysis: Dict[str, Any]):
        """Check service configuration"""
        try:
            project_info = analysis["project_info"]
            services = project_info.get("services", [])
            
            if not services:
                analysis["issues"].append("No services found in project")
                return
            
            for service in services:
                # Check for health check configuration
                if not service.get("healthcheckPath"):
                    analysis["warnings"].append(f"Service {service['name']} has no health check configured")
                
                # Check for public networking
                if service.get("publicNetworking", {}).get("enabled"):
                    analysis["recommendations"].append(f"Service {service['name']} has public networking enabled")
                
        except Exception as e:
            logger.warning(f"Error checking service configuration: {str(e)}")
    
    async def _check_deployment_status(self, analysis: Dict[str, Any]):
        """Check deployment status"""
        try:
            project_id = analysis["project_id"]
            status_info = await self.get_project_status(project_id)
            
            if status_info["status"] == "failed":
                analysis["issues"].append("Latest deployment failed")
            elif status_info["status"] == "building":
                analysis["warnings"].append("Project is currently building")
            
            # Check for old deployments
            if status_info["last_deployment"]:
                last_deploy = datetime.fromisoformat(status_info["last_deployment"].replace('Z', '+00:00'))
                hours_since_deploy = (datetime.utcnow() - last_deploy).total_seconds() / 3600
                
                if hours_since_deploy > 24:
                    analysis["warnings"].append(f"Last deployment was {hours_since_deploy:.1f} hours ago")
            
        except Exception as e:
            logger.warning(f"Error checking deployment status: {str(e)}")
    
    async def trigger_deployment(self, project_id: str, service_id: Optional[str] = None) -> Dict[str, Any]:
        """Trigger a new deployment"""
        if not self.token:
            raise Exception("Railway token not configured")
        
        async with httpx.AsyncClient() as client:
            try:
                if service_id:
                    response = await client.post(
                        f"{self.api_base}/services/{service_id}/deploy",
                        headers=self.headers
                    )
                else:
                    response = await client.post(
                        f"{self.api_base}/projects/{project_id}/deploy",
                        headers=self.headers
                    )
                
                response.raise_for_status()
                return response.json()
                
            except httpx.HTTPError as e:
                logger.error(f"Error triggering deployment: {str(e)}")
                raise Exception(f"Failed to trigger deployment: {str(e)}")
    
    async def get_user_projects(self) -> List[Dict[str, Any]]:
        """Get all user's Railway projects"""
        if not self.token:
            raise Exception("Railway token not configured")
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{self.api_base}/projects",
                    headers=self.headers
                )
                response.raise_for_status()
                return response.json()
                
            except httpx.HTTPError as e:
                logger.error(f"Error fetching user projects: {str(e)}")
                raise Exception(f"Failed to fetch projects: {str(e)}")
