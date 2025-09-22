# Railway Project Monitor - API Reference

## Base URL

```
https://your-app.railway.app/api
```

## Authentication

Most endpoints require a valid Railway token. Include it in the `Authorization` header:

```
Authorization: Bearer your_railway_token
```

## Endpoints

### Health Check

#### GET /health

Check application health status.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00Z",
  "services": {
    "database": "connected",
    "ai_service": "ready",
    "railway_service": "ready",
    "monitoring_service": "active"
  }
}
```

### Projects

#### POST /api/projects

Create a new monitored project.

**Request Body:**
```json
{
  "name": "My Project",
  "railway_project_id": "abc123",
  "description": "My awesome Railway project",
  "monitoring_config": {
    "summary_frequency": "daily",
    "monitoring_depth": "detailed"
  }
}
```

**Response:**
```json
{
  "id": 1,
  "name": "My Project",
  "railway_project_id": "abc123",
  "description": "My awesome Railway project",
  "monitoring_config": {
    "summary_frequency": "daily",
    "monitoring_depth": "detailed"
  },
  "status": {},
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z"
}
```

#### GET /api/projects

Get all monitored projects.

**Response:**
```json
[
  {
    "id": 1,
    "name": "My Project",
    "railway_project_id": "abc123",
    "description": "My awesome Railway project",
    "monitoring_config": {
      "summary_frequency": "daily",
      "monitoring_depth": "detailed"
    },
    "status": {
      "status": "healthy",
      "last_deployment": "2024-01-15T09:00:00Z"
    },
    "created_at": "2024-01-15T10:30:00Z",
    "updated_at": "2024-01-15T10:30:00Z"
  }
]
```

#### GET /api/projects/{project_id}

Get specific project details.

**Response:**
```json
{
  "id": 1,
  "name": "My Project",
  "railway_project_id": "abc123",
  "description": "My awesome Railway project",
  "monitoring_config": {
    "summary_frequency": "daily",
    "monitoring_depth": "detailed"
  },
  "status": {
    "status": "healthy",
    "last_deployment": "2024-01-15T09:00:00Z",
    "services": [
      {
        "id": "service123",
        "name": "web",
        "status": "SUCCESS",
        "last_deployment": "2024-01-15T09:00:00Z"
      }
    ]
  },
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z"
}
```

#### GET /api/projects/{project_id}/status

Get real-time project status.

**Response:**
```json
{
  "project_id": "1",
  "name": "My Project",
  "status": "healthy",
  "last_deployment": "2024-01-15T09:00:00Z",
  "error_count": 0,
  "response_time": 120.5
}
```

### Insights

#### POST /api/insights

Create a new AI-powered insight.

**Request Body:**
```json
{
  "project_id": "1",
  "data_type": "logs",
  "data": {
    "logs": ["Error: Database connection failed", "Warning: High memory usage"],
    "metrics": {
      "cpu_usage": 85.2,
      "memory_usage": 78.1
    }
  },
  "analysis_type": "comprehensive"
}
```

**Response:**
```json
{
  "id": 1,
  "project_id": 1,
  "title": "Database Connection Issues Detected",
  "content": "Analysis shows intermittent database connection failures...",
  "insight_type": "warning",
  "confidence": 0.85,
  "action_items": [
    "Check database connection pool settings",
    "Monitor database server resources"
  ],
  "created_at": "2024-01-15T10:30:00Z"
}
```

#### GET /api/insights

Get insights, optionally filtered by project.

**Query Parameters:**
- `project_id` (optional): Filter by project ID
- `limit` (optional): Number of insights to return (default: 50)

**Response:**
```json
[
  {
    "id": 1,
    "project_id": 1,
    "title": "Database Connection Issues Detected",
    "content": "Analysis shows intermittent database connection failures...",
    "insight_type": "warning",
    "confidence": 0.85,
    "action_items": [
      "Check database connection pool settings",
      "Monitor database server resources"
    ],
    "created_at": "2024-01-15T10:30:00Z"
  }
]
```

### Alerts

#### GET /api/alerts

Get active alerts.

**Query Parameters:**
- `active_only` (optional): Only return active alerts (default: true)

**Response:**
```json
[
  {
    "id": 1,
    "project_id": 1,
    "type": "status_change",
    "title": "Project Status Changed",
    "message": "Status changed from healthy to failed",
    "severity": "high",
    "status": "active",
    "data": {
      "previous_status": "healthy",
      "current_status": "failed"
    },
    "created_at": "2024-01-15T10:30:00Z",
    "resolved_at": null
  }
]
```

### Deployment Analysis

#### POST /api/analyze-deployment

Analyze a Railway project for deployment issues.

**Request Body:**
```json
{
  "railway_project_id": "abc123",
  "github_repo": "owner/repo",
  "environment_vars": {
    "DATABASE_URL": "postgresql://...",
    "API_KEY": "sk-..."
  }
}
```

**Response:**
```json
{
  "analysis": {
    "project_id": "abc123",
    "github_repo": "owner/repo",
    "environment_vars": {
      "DATABASE_URL": "postgresql://...",
      "API_KEY": "sk-..."
    },
    "issues": [],
    "warnings": [
      "Missing common environment variable: SECRET_KEY"
    ],
    "recommendations": [
      "Add SECRET_KEY environment variable",
      "Configure health check endpoint"
    ],
    "status": "needs_config"
  },
  "recommendations": {
    "status": "needs_config",
    "issues": [
      "Missing common environment variable: SECRET_KEY"
    ],
    "recommendations": [
      "Add SECRET_KEY environment variable",
      "Configure health check endpoint"
    ],
    "environment_variables": {
      "SECRET_KEY": "your-secret-key-here"
    },
    "deployment_steps": [
      "1. Add SECRET_KEY environment variable",
      "2. Configure health check endpoint",
      "3. Deploy the application"
    ],
    "estimated_time": "5 minutes",
    "risk_level": "Low"
  },
  "status": "success"
}
```

### Monitoring

#### POST /api/monitoring/start/{project_id}

Start monitoring a project.

**Response:**
```json
{
  "status": "success",
  "message": "Monitoring started"
}
```

#### POST /api/monitoring/stop/{project_id}

Stop monitoring a project.

**Response:**
```json
{
  "status": "success",
  "message": "Monitoring stopped"
}
```

#### GET /api/monitoring/metrics/{project_id}

Get monitoring metrics for a project.

**Query Parameters:**
- `hours` (optional): Time range in hours (default: 24)

**Response:**
```json
{
  "project_id": "1",
  "time_range": "24 hours",
  "railway_metrics": {
    "cpu_usage": [45.2, 48.1, 52.3],
    "memory_usage": [78.1, 79.2, 81.5],
    "response_time": [120.5, 118.2, 125.8]
  },
  "stored_metrics": [
    {
      "id": 1,
      "project_id": 1,
      "timestamp": "2024-01-15T10:30:00Z",
      "status": "healthy",
      "error_count": 0,
      "warning_count": 2,
      "log_count": 150,
      "services": [
        {
          "id": "service123",
          "name": "web",
          "status": "SUCCESS"
        }
      ],
      "raw_data": {
        "status": {
          "status": "healthy",
          "last_deployment": "2024-01-15T09:00:00Z"
        },
        "log_sample": [
          "2024-01-15T10:30:00Z INFO: Application started",
          "2024-01-15T10:30:01Z WARN: High memory usage detected"
        ]
      }
    }
  ],
  "summary": {
    "total_checks": 24,
    "avg_error_rate": 0.02,
    "status_trend": "stable",
    "last_24h_errors": 2
  }
}
```

## Error Responses

All endpoints may return error responses in the following format:

```json
{
  "error": "Error message",
  "detail": "Additional error details",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### Common HTTP Status Codes

- `200` - Success
- `201` - Created
- `400` - Bad Request
- `401` - Unauthorized
- `404` - Not Found
- `500` - Internal Server Error

## Rate Limiting

API requests are rate limited to prevent abuse:

- **Authenticated requests**: 1000 requests per hour
- **Unauthenticated requests**: 100 requests per hour

Rate limit headers are included in responses:

```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 999
X-RateLimit-Reset: 1642248000
```

## Webhooks

### Railway Webhook Events

The application can receive webhook events from Railway:

**Webhook URL:** `https://your-app.railway.app/api/webhooks/railway`

**Event Types:**
- `deployment.created`
- `deployment.succeeded`
- `deployment.failed`
- `service.created`
- `service.deleted`

**Webhook Payload Example:**
```json
{
  "type": "deployment.succeeded",
  "project": {
    "id": "abc123",
    "name": "My Project"
  },
  "service": {
    "id": "service123",
    "name": "web"
  },
  "deployment": {
    "id": "deploy123",
    "status": "SUCCESS",
    "createdAt": "2024-01-15T10:30:00Z"
  },
  "timestamp": "2024-01-15T10:30:00Z"
}
```

## SDK Examples

### Python

```python
import requests

# Base URL
BASE_URL = "https://your-app.railway.app/api"

# Headers
headers = {
    "Authorization": "Bearer your_railway_token",
    "Content-Type": "application/json"
}

# Create a project
response = requests.post(f"{BASE_URL}/projects", json={
    "name": "My Project",
    "railway_project_id": "abc123",
    "description": "My awesome Railway project"
}, headers=headers)

project = response.json()
print(f"Created project: {project['name']}")

# Get insights
response = requests.get(f"{BASE_URL}/insights", headers=headers)
insights = response.json()

for insight in insights:
    print(f"Insight: {insight['title']}")
```

### JavaScript

```javascript
const BASE_URL = 'https://your-app.railway.app/api';
const headers = {
  'Authorization': 'Bearer your_railway_token',
  'Content-Type': 'application/json'
};

// Create a project
const createProject = async () => {
  const response = await fetch(`${BASE_URL}/projects`, {
    method: 'POST',
    headers,
    body: JSON.stringify({
      name: 'My Project',
      railway_project_id: 'abc123',
      description: 'My awesome Railway project'
    })
  });
  
  const project = await response.json();
  console.log(`Created project: ${project.name}`);
};

// Get insights
const getInsights = async () => {
  const response = await fetch(`${BASE_URL}/insights`, { headers });
  const insights = await response.json();
  
  insights.forEach(insight => {
    console.log(`Insight: ${insight.title}`);
  });
};
```

### cURL

```bash
# Create a project
curl -X POST "https://your-app.railway.app/api/projects" \
  -H "Authorization: Bearer your_railway_token" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My Project",
    "railway_project_id": "abc123",
    "description": "My awesome Railway project"
  }'

# Get insights
curl -X GET "https://your-app.railway.app/api/insights" \
  -H "Authorization: Bearer your_railway_token"

# Analyze deployment
curl -X POST "https://your-app.railway.app/api/analyze-deployment" \
  -H "Authorization: Bearer your_railway_token" \
  -H "Content-Type: application/json" \
  -d '{
    "railway_project_id": "abc123",
    "github_repo": "owner/repo",
    "environment_vars": {
      "DATABASE_URL": "postgresql://...",
      "API_KEY": "sk-..."
    }
  }'
```

---

**Need more help?** Check out our [full documentation](https://docs.railwaymonitor.com) or [join our Discord community](https://discord.gg/railwaymonitor).
