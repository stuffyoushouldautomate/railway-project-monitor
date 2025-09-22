import os
import asyncio
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import asyncpg
import json

logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self):
        self.connection_pool = None
        self.database_url = os.getenv("DATABASE_URL")
    
    async def initialize(self):
        """Initialize database connection pool"""
        if not self.database_url:
            logger.warning("DATABASE_URL not set, using in-memory storage")
            return
        
        try:
            self.connection_pool = await asyncpg.create_pool(
                self.database_url,
                min_size=1,
                max_size=10,
                command_timeout=60
            )
            
            # Create tables if they don't exist
            await self._create_tables()
            logger.info("Database initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing database: {str(e)}")
            raise
    
    async def close(self):
        """Close database connection pool"""
        if self.connection_pool:
            await self.connection_pool.close()
            logger.info("Database connection pool closed")
    
    async def test_connection(self) -> bool:
        """Test database connection"""
        if not self.connection_pool:
            return False
        
        try:
            async with self.connection_pool.acquire() as conn:
                await conn.fetchval("SELECT 1")
            return True
        except Exception as e:
            logger.error(f"Database connection test failed: {str(e)}")
            return False
    
    async def _create_tables(self):
        """Create database tables"""
        async with self.connection_pool.acquire() as conn:
            # Projects table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS projects (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    railway_project_id VARCHAR(255) UNIQUE NOT NULL,
                    description TEXT,
                    monitoring_config JSONB DEFAULT '{}',
                    status JSONB DEFAULT '{}',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Insights table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS insights (
                    id SERIAL PRIMARY KEY,
                    project_id INTEGER REFERENCES projects(id) ON DELETE CASCADE,
                    title VARCHAR(255) NOT NULL,
                    content TEXT NOT NULL,
                    insight_type VARCHAR(50) DEFAULT 'info',
                    confidence DECIMAL(3,2) DEFAULT 0.5,
                    action_items JSONB DEFAULT '[]',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Alerts table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS alerts (
                    id SERIAL PRIMARY KEY,
                    project_id INTEGER REFERENCES projects(id) ON DELETE CASCADE,
                    type VARCHAR(100) NOT NULL,
                    title VARCHAR(255) NOT NULL,
                    message TEXT NOT NULL,
                    severity VARCHAR(20) DEFAULT 'medium',
                    status VARCHAR(20) DEFAULT 'active',
                    data JSONB DEFAULT '{}',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    resolved_at TIMESTAMP
                )
            """)
            
            # Metrics table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS metrics (
                    id SERIAL PRIMARY KEY,
                    project_id INTEGER REFERENCES projects(id) ON DELETE CASCADE,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    status VARCHAR(50),
                    error_count INTEGER DEFAULT 0,
                    warning_count INTEGER DEFAULT 0,
                    log_count INTEGER DEFAULT 0,
                    services JSONB DEFAULT '[]',
                    raw_data JSONB DEFAULT '{}'
                )
            """)
            
            # Create indexes
            await conn.execute("CREATE INDEX IF NOT EXISTS idx_projects_railway_id ON projects(railway_project_id)")
            await conn.execute("CREATE INDEX IF NOT EXISTS idx_insights_project_id ON insights(project_id)")
            await conn.execute("CREATE INDEX IF NOT EXISTS idx_insights_created_at ON insights(created_at)")
            await conn.execute("CREATE INDEX IF NOT EXISTS idx_alerts_project_id ON alerts(project_id)")
            await conn.execute("CREATE INDEX IF NOT EXISTS idx_alerts_status ON alerts(status)")
            await conn.execute("CREATE INDEX IF NOT EXISTS idx_metrics_project_id ON metrics(project_id)")
            await conn.execute("CREATE INDEX IF NOT EXISTS idx_metrics_timestamp ON metrics(timestamp)")
    
    async def create_project(self, project_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new project"""
        if not self.connection_pool:
            # In-memory fallback
            project_id = len(self._memory_projects) + 1
            project = {
                "id": project_id,
                **project_data
            }
            self._memory_projects[project_id] = project
            return project
        
        async with self.connection_pool.acquire() as conn:
            result = await conn.fetchrow("""
                INSERT INTO projects (name, railway_project_id, description, monitoring_config)
                VALUES ($1, $2, $3, $4)
                RETURNING *
            """, 
                project_data["name"],
                project_data["railway_project_id"],
                project_data.get("description", ""),
                json.dumps(project_data.get("monitoring_config", {}))
            )
            return dict(result)
    
    async def get_project(self, project_id: str) -> Optional[Dict[str, Any]]:
        """Get project by ID"""
        if not self.connection_pool:
            return self._memory_projects.get(int(project_id))
        
        async with self.connection_pool.acquire() as conn:
            result = await conn.fetchrow(
                "SELECT * FROM projects WHERE id = $1",
                int(project_id)
            )
            return dict(result) if result else None
    
    async def get_projects(self) -> List[Dict[str, Any]]:
        """Get all projects"""
        if not self.connection_pool:
            return list(self._memory_projects.values())
        
        async with self.connection_pool.acquire() as conn:
            results = await conn.fetch("SELECT * FROM projects ORDER BY created_at DESC")
            return [dict(row) for row in results]
    
    async def update_project_status(self, project_id: str, status: Dict[str, Any]):
        """Update project status"""
        if not self.connection_pool:
            if int(project_id) in self._memory_projects:
                self._memory_projects[int(project_id)]["status"] = status
            return
        
        async with self.connection_pool.acquire() as conn:
            await conn.execute("""
                UPDATE projects 
                SET status = $1, updated_at = CURRENT_TIMESTAMP 
                WHERE id = $2
            """, json.dumps(status), int(project_id))
    
    async def create_insight(self, insight_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new insight"""
        if not self.connection_pool:
            # In-memory fallback
            insight_id = len(self._memory_insights) + 1
            insight = {
                "id": insight_id,
                **insight_data
            }
            self._memory_insights[insight_id] = insight
            return insight
        
        async with self.connection_pool.acquire() as conn:
            result = await conn.fetchrow("""
                INSERT INTO insights (project_id, title, content, insight_type, confidence, action_items)
                VALUES ($1, $2, $3, $4, $5, $6)
                RETURNING *
            """,
                insight_data["project_id"],
                insight_data["title"],
                insight_data["content"],
                insight_data.get("insight_type", "info"),
                insight_data.get("confidence", 0.5),
                json.dumps(insight_data.get("action_items", []))
            )
            return dict(result)
    
    async def get_insights(
        self,
        project_id: Optional[str] = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """Get insights, optionally filtered by project"""
        if not self.connection_pool:
            insights = list(self._memory_insights.values())
            if project_id:
                insights = [i for i in insights if i["project_id"] == int(project_id)]
            return insights[-limit:]
        
        async with self.connection_pool.acquire() as conn:
            if project_id:
                results = await conn.fetch("""
                    SELECT * FROM insights 
                    WHERE project_id = $1 
                    ORDER BY created_at DESC 
                    LIMIT $2
                """, int(project_id), limit)
            else:
                results = await conn.fetch("""
                    SELECT * FROM insights 
                    ORDER BY created_at DESC 
                    LIMIT $1
                """, limit)
            return [dict(row) for row in results]
    
    async def get_insight(self, insight_id: str) -> Optional[Dict[str, Any]]:
        """Get insight by ID"""
        if not self.connection_pool:
            return self._memory_insights.get(int(insight_id))
        
        async with self.connection_pool.acquire() as conn:
            result = await conn.fetchrow(
                "SELECT * FROM insights WHERE id = $1",
                int(insight_id)
            )
            return dict(result) if result else None
    
    async def create_alert(self, alert_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new alert"""
        if not self.connection_pool:
            # In-memory fallback
            alert_id = len(self._memory_alerts) + 1
            alert = {
                "id": alert_id,
                **alert_data
            }
            self._memory_alerts[alert_id] = alert
            return alert
        
        async with self.connection_pool.acquire() as conn:
            result = await conn.fetchrow("""
                INSERT INTO alerts (project_id, type, title, message, severity, data)
                VALUES ($1, $2, $3, $4, $5, $6)
                RETURNING *
            """,
                alert_data["project_id"],
                alert_data["type"],
                alert_data["title"],
                alert_data["message"],
                alert_data.get("severity", "medium"),
                json.dumps(alert_data.get("data", {}))
            )
            return dict(result)
    
    async def get_alerts(self, active_only: bool = True) -> List[Dict[str, Any]]:
        """Get alerts"""
        if not self.connection_pool:
            alerts = list(self._memory_alerts.values())
            if active_only:
                alerts = [a for a in alerts if a.get("status") == "active"]
            return alerts
        
        async with self.connection_pool.acquire() as conn:
            if active_only:
                results = await conn.fetch("""
                    SELECT * FROM alerts 
                    WHERE status = 'active' 
                    ORDER BY created_at DESC
                """)
            else:
                results = await conn.fetch("""
                    SELECT * FROM alerts 
                    ORDER BY created_at DESC
                """)
            return [dict(row) for row in results]
    
    async def store_metrics(self, metrics_data: Dict[str, Any]):
        """Store monitoring metrics"""
        if not self.connection_pool:
            # In-memory fallback
            metric_id = len(self._memory_metrics) + 1
            metric = {
                "id": metric_id,
                **metrics_data
            }
            self._memory_metrics[metric_id] = metric
            return
        
        async with self.connection_pool.acquire() as conn:
            await conn.execute("""
                INSERT INTO metrics (project_id, status, error_count, warning_count, log_count, services, raw_data)
                VALUES ($1, $2, $3, $4, $5, $6, $7)
            """,
                metrics_data["project_id"],
                metrics_data.get("status", "unknown"),
                metrics_data.get("error_count", 0),
                metrics_data.get("warning_count", 0),
                metrics_data.get("log_count", 0),
                json.dumps(metrics_data.get("services", [])),
                json.dumps(metrics_data.get("raw_data", {}))
            )
    
    async def get_project_metrics(
        self,
        project_id: str,
        hours: int = 24
    ) -> List[Dict[str, Any]]:
        """Get project metrics for specified time range"""
        if not self.connection_pool:
            metrics = [m for m in self._memory_metrics.values() if m["project_id"] == int(project_id)]
            return metrics[-hours:]  # Return last N metrics
        
        async with self.connection_pool.acquire() as conn:
            results = await conn.fetch("""
                SELECT * FROM metrics 
                WHERE project_id = $1 
                AND timestamp >= CURRENT_TIMESTAMP - INTERVAL '%s hours'
                ORDER BY timestamp DESC
            """, int(project_id), hours)
            return [dict(row) for row in results]
    
    # In-memory storage fallback
    _memory_projects = {}
    _memory_insights = {}
    _memory_alerts = {}
    _memory_metrics = {}
