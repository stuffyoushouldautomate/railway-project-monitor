# Railway Project Monitor - Troubleshooting Guide

## 🚨 Common Issues

### Deployment Issues

#### "Build Failed" Error

**Symptoms:**
- Railway deployment fails during build step
- Error messages about missing dependencies

**Solutions:**
1. Check `requirements.txt` for all dependencies
2. Ensure Python version compatibility (3.11+)
3. Verify `Dockerfile` is correct
4. Check Railway build logs for specific errors

```bash
# Test build locally
docker build -t railway-monitor .
docker run -p 8000:8000 railway-monitor
```

#### "Environment Variables Not Set" Error

**Symptoms:**
- App starts but shows "No AI providers available"
- Database connection errors

**Solutions:**
1. Set required environment variables in Railway dashboard
2. Verify variable names are correct (case-sensitive)
3. Check that API keys are valid

```bash
# Check environment variables
railway variables
```

#### "Port Already in Use" Error

**Symptoms:**
- App fails to start
- Port binding errors

**Solutions:**
1. Ensure `PORT` environment variable is set
2. Check that no other services are using the port
3. Verify Railway's port configuration

### Runtime Issues

#### "Database Connection Failed"

**Symptoms:**
- Health check shows database as disconnected
- Database-related errors in logs

**Solutions:**
1. Check `DATABASE_URL` environment variable
2. Verify PostgreSQL service is running
3. Check database credentials
4. Ensure database service is accessible

```bash
# Test database connection
psql $DATABASE_URL -c "SELECT 1;"
```

#### "AI Service Not Available"

**Symptoms:**
- "No AI providers available" error
- AI-related features not working

**Solutions:**
1. Verify at least one API key is set:
   - `OPENAI_API_KEY`
   - `GOOGLE_API_KEY`
   - `ANTHROPIC_API_KEY`
2. Check API key validity and credits
3. Test API keys individually

```python
# Test OpenAI API
import openai
openai.api_key = "your-key"
response = openai.ChatCompletion.create(
    model="gpt-3.5-turbo",
    messages=[{"role": "user", "content": "Hello"}]
)
```

#### "Railway Token Invalid"

**Symptoms:**
- Cannot fetch Railway project data
- "Railway token not configured" error

**Solutions:**
1. Generate new Railway token in dashboard
2. Set `RAILWAY_TOKEN` environment variable
3. Verify token has necessary permissions
4. Check token hasn't expired

```bash
# Test Railway token
curl -H "Authorization: Bearer $RAILWAY_TOKEN" \
  https://backboard.railway.app/v1/projects
```

### Monitoring Issues

#### "Project Not Found"

**Symptoms:**
- Cannot add Railway project
- "Project not found" error

**Solutions:**
1. Verify Railway project ID is correct
2. Check Railway token has access to project
3. Ensure project exists and is accessible
4. Try refreshing project list

#### "Monitoring Not Starting"

**Symptoms:**
- Project added but not being monitored
- No insights generated

**Solutions:**
1. Check monitoring service is running
2. Verify project configuration
3. Check logs for monitoring errors
4. Restart monitoring service

```bash
# Check monitoring status
curl https://your-app.railway.app/api/monitoring/metrics/project-id
```

#### "No Insights Generated"

**Symptoms:**
- Monitoring active but no AI insights
- Empty insights list

**Solutions:**
1. Check AI service configuration
2. Verify project has activity to analyze
3. Check AI API quotas and limits
4. Review AI service logs

### Performance Issues

#### "Slow Response Times"

**Symptoms:**
- API requests taking too long
- UI loading slowly

**Solutions:**
1. Check database query performance
2. Optimize AI API calls
3. Enable caching
4. Scale Railway service

```python
# Add database indexes
CREATE INDEX idx_insights_created_at ON insights(created_at);
CREATE INDEX idx_metrics_project_timestamp ON metrics(project_id, timestamp);
```

#### "High Memory Usage"

**Symptoms:**
- Service using too much memory
- Out of memory errors

**Solutions:**
1. Optimize data processing
2. Implement pagination
3. Clean up old data
4. Upgrade Railway plan

#### "Database Connection Pool Exhausted"

**Symptoms:**
- Database connection errors
- "Too many connections" error

**Solutions:**
1. Implement connection pooling
2. Close unused connections
3. Optimize database queries
4. Increase connection limit

## 🔍 Debugging Tools

### Health Check Endpoint

Check overall application health:

```bash
curl https://your-app.railway.app/health
```

**Expected Response:**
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

### Log Analysis

View application logs in Railway dashboard:

1. Go to Railway project
2. Click on service
3. View "Deployments" tab
4. Check logs for errors

### Database Debugging

Connect to database directly:

```bash
# Using Railway CLI
railway connect

# Using psql
psql $DATABASE_URL
```

### API Testing

Test API endpoints:

```bash
# Test project creation
curl -X POST "https://your-app.railway.app/api/projects" \
  -H "Content-Type: application/json" \
  -d '{"name": "Test", "railway_project_id": "test123"}'

# Test insights
curl "https://your-app.railway.app/api/insights"
```

## 🛠️ Advanced Troubleshooting

### Custom Logging

Enable detailed logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Database Query Optimization

Check slow queries:

```sql
-- Enable query logging
SET log_statement = 'all';
SET log_min_duration_statement = 1000;

-- Check active connections
SELECT * FROM pg_stat_activity;
```

### Memory Profiling

Profile memory usage:

```python
import tracemalloc
tracemalloc.start()

# Your code here

current, peak = tracemalloc.get_traced_memory()
print(f"Current memory usage: {current / 1024 / 1024:.1f} MB")
print(f"Peak memory usage: {peak / 1024 / 1024:.1f} MB")
```

### Network Debugging

Check network connectivity:

```bash
# Test Railway API
curl -v https://backboard.railway.app/v1/projects

# Test AI APIs
curl -H "Authorization: Bearer $OPENAI_API_KEY" \
  https://api.openai.com/v1/models
```

## 📊 Monitoring and Alerting

### Set Up Alerts

Configure alerts for common issues:

```json
{
  "alerts": [
    {
      "name": "High Error Rate",
      "condition": "error_count > 10",
      "action": "email",
      "recipients": ["admin@example.com"]
    },
    {
      "name": "Database Down",
      "condition": "database_status != 'connected'",
      "action": "slack",
      "webhook": "https://hooks.slack.com/..."
    }
  ]
}
```

### Performance Monitoring

Monitor key metrics:

- Response times
- Error rates
- Memory usage
- Database connections
- API quota usage

### Log Aggregation

Set up log aggregation:

```yaml
# docker-compose.yml
version: '3'
services:
  app:
    image: railway-monitor
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
```

## 🆘 Getting Help

### Self-Help Resources

1. **Documentation**: [Full docs](https://docs.railwaymonitor.com)
2. **API Reference**: [API docs](https://docs.railwaymonitor.com/api)
3. **GitHub Issues**: [Report bugs](https://github.com/your-username/railway-project-monitor/issues)
4. **Discord Community**: [Get help](https://discord.gg/railwaymonitor)

### Contact Support

- **Email**: support@railwaymonitor.com
- **Discord**: #support channel
- **GitHub**: Create an issue

### When Reporting Issues

Include the following information:

1. **Error Message**: Exact error text
2. **Steps to Reproduce**: What you did before the error
3. **Environment**: Railway plan, Python version, etc.
4. **Logs**: Relevant log entries
5. **Configuration**: Environment variables (without secrets)

### Example Issue Report

```
**Issue**: Database connection failed

**Environment**:
- Railway Plan: Pro
- Python Version: 3.11
- Database: PostgreSQL

**Steps to Reproduce**:
1. Deploy application
2. Try to add a project
3. Error occurs

**Error Message**:
```
Database connection failed: connection refused
```

**Logs**:
```
2024-01-15 10:30:00 ERROR: Database connection failed
2024-01-15 10:30:01 ERROR: Failed to create project
```

**Configuration**:
- DATABASE_URL: postgresql://...
- RAILWAY_TOKEN: railway_...
```

---

**Still having issues?** Join our [Discord community](https://discord.gg/railwaymonitor) for real-time help!
