from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum

class InsightType(str, Enum):
    SUCCESS = "success"
    WARNING = "warning"
    ERROR = "error"
    INFO = "info"
    FOLLOWUP = "followup"

class SeverityLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class MonitoringDepth(str, Enum):
    BASIC = "basic"
    DETAILED = "detailed"
    COMPREHENSIVE = "comprehensive"

class SummaryFrequency(str, Enum):
    HOURLY = "hourly"
    DAILY = "daily"
    WEEKLY = "weekly"

# Request Models
class ProjectCreate(BaseModel):
    name: str = Field(..., description="Project name")
    railway_project_id: str = Field(..., description="Railway project ID")
    description: Optional[str] = Field(None, description="Project description")
    monitoring_config: Dict[str, Any] = Field(default_factory=dict, description="Monitoring configuration")

class InsightCreate(BaseModel):
    project_id: str = Field(..., description="Project ID")
    data_type: str = Field(..., description="Type of data being analyzed")
    data: Dict[str, Any] = Field(..., description="Data to analyze")
    analysis_type: str = Field(default="comprehensive", description="Type of analysis to perform")

class APIConfig(BaseModel):
    openai_api_key: Optional[str] = Field(None, description="OpenAI API key")
    google_api_key: Optional[str] = Field(None, description="Google Gemini API key")
    anthropic_api_key: Optional[str] = Field(None, description="Anthropic Claude API key")

class MonitoringConfig(BaseModel):
    summary_frequency: SummaryFrequency = Field(default=SummaryFrequency.DAILY, description="How often to generate summaries")
    monitoring_depth: MonitoringDepth = Field(default=MonitoringDepth.DETAILED, description="Level of monitoring detail")
    alert_preferences: List[str] = Field(default_factory=list, description="Alert notification preferences")

# Response Models
class ProjectResponse(BaseModel):
    id: int
    name: str
    railway_project_id: str
    description: Optional[str]
    monitoring_config: Dict[str, Any]
    status: Dict[str, Any]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class InsightResponse(BaseModel):
    id: int
    project_id: int
    title: str
    content: str
    insight_type: InsightType
    confidence: float
    action_items: List[str]
    created_at: datetime

    class Config:
        from_attributes = True

class AlertResponse(BaseModel):
    id: int
    project_id: int
    type: str
    title: str
    message: str
    severity: SeverityLevel
    status: str
    data: Dict[str, Any]
    created_at: datetime
    resolved_at: Optional[datetime]

    class Config:
        from_attributes = True

class MetricsResponse(BaseModel):
    id: int
    project_id: int
    timestamp: datetime
    status: str
    error_count: int
    warning_count: int
    log_count: int
    services: List[Dict[str, Any]]
    raw_data: Dict[str, Any]

    class Config:
        from_attributes = True

# Analysis Models
class DeploymentAnalysis(BaseModel):
    project_id: str
    github_repo: str
    environment_vars: Dict[str, str]
    issues: List[str]
    warnings: List[str]
    recommendations: List[str]
    status: str
    project_info: Optional[Dict[str, Any]] = None

class LogAnalysis(BaseModel):
    summary: str
    issues: List[str]
    patterns: List[str]
    recommendations: List[str]
    severity: SeverityLevel
    performance_metrics: Dict[str, float]
    business_impact: str

class AIInsight(BaseModel):
    title: str
    content: str
    type: InsightType
    confidence: float
    action_items: List[str]
    requires_followup: bool = False
    followup_delay: Optional[int] = None
    business_impact: Optional[str] = None
    technical_complexity: Optional[str] = None

class DeploymentRecommendations(BaseModel):
    status: str
    issues: List[str]
    recommendations: List[str]
    environment_variables: Dict[str, str]
    deployment_steps: List[str]
    estimated_time: str
    risk_level: str

# Configuration Models
class UserPreferences(BaseModel):
    api_config: APIConfig
    monitoring_config: MonitoringConfig
    notification_preferences: Dict[str, Any] = Field(default_factory=dict)

class ProjectSettings(BaseModel):
    project_id: str
    monitoring_enabled: bool = True
    alert_thresholds: Dict[str, float] = Field(default_factory=dict)
    custom_rules: List[Dict[str, Any]] = Field(default_factory=list)

# Dashboard Models
class DashboardStats(BaseModel):
    total_projects: int
    active_projects: int
    total_insights: int
    active_alerts: int
    avg_uptime: float
    last_24h_errors: int

class ProjectSummary(BaseModel):
    project_id: str
    name: str
    status: str
    last_deployment: Optional[datetime]
    error_count_24h: int
    warning_count_24h: int
    avg_response_time: Optional[float]
    uptime_percentage: float

class RecentActivity(BaseModel):
    id: str
    type: str
    title: str
    description: str
    timestamp: datetime
    severity: Optional[SeverityLevel] = None
    project_id: Optional[str] = None

# Error Models
class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class ValidationError(BaseModel):
    field: str
    message: str
    value: Any

# Webhook Models
class WebhookPayload(BaseModel):
    event_type: str
    project_id: str
    data: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class RailwayWebhook(BaseModel):
    """Railway webhook payload structure"""
    type: str
    project: Dict[str, Any]
    service: Optional[Dict[str, Any]] = None
    deployment: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
