# Railway Project Monitor - Deployment Guide

## 🚀 Quick Deployment

### Option 1: Railway Template (Recommended)

1. **Click the Deploy Button**
   ```
   [![Deploy on Railway](https://railway.app/button.svg)](https://railway.app/template/your-template-id)
   ```

2. **Follow the Setup Wizard**
   - Connect your GitHub account
   - Configure environment variables
   - Deploy with one click

### Option 2: Manual Deployment

1. **Create Railway Project**
   ```bash
   railway login
   railway init
   ```

2. **Set Environment Variables**
   ```bash
   railway variables set OPENAI_API_KEY=your_openai_key
   railway variables set RAILWAY_TOKEN=your_railway_token
   ```

3. **Deploy**
   ```bash
   railway up
   ```

## 🔧 Environment Configuration

### Required Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key | `sk-...` |
| `GOOGLE_API_KEY` | Google Gemini API key | `AI...` |
| `ANTHROPIC_API_KEY` | Anthropic Claude API key | `sk-ant-...` |
| `RAILWAY_TOKEN` | Railway API token | `railway_...` |

### Optional Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection | Auto-generated |
| `SECRET_KEY` | Application secret | Auto-generated |
| `PORT` | Application port | 8000 |
| `NODE_ENV` | Node environment | production |

## 📊 Monitoring Setup

### 1. Connect Railway Projects

After deployment, connect your Railway projects:

```bash
# Get your Railway project ID
railway status

# Add project to monitoring
curl -X POST "https://your-app.railway.app/api/projects" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My Project",
    "railway_project_id": "your-project-id",
    "description": "My awesome Railway project"
  }'
```

### 2. Configure Monitoring

Set up monitoring preferences:

- **Summary Frequency**: How often to generate insights
- **Monitoring Depth**: Level of analysis detail
- **Alert Preferences**: Notification settings

### 3. Start Monitoring

```bash
# Start monitoring a project
curl -X POST "https://your-app.railway.app/api/monitoring/start/project-id"
```

## 🔍 Health Checks

### Application Health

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

### Service Status

Check individual service status:

```bash
# Database
curl https://your-app.railway.app/api/health/database

# AI Service
curl https://your-app.railway.app/api/health/ai

# Railway Service
curl https://your-app.railway.app/api/health/railway
```

## 📈 Scaling

### Horizontal Scaling

Railway automatically scales your application based on traffic. For manual scaling:

```bash
# Scale to 3 instances
railway scale 3
```

### Database Scaling

Upgrade to Railway's PostgreSQL Pro for better performance:

1. Go to Railway dashboard
2. Select your database service
3. Upgrade to Pro plan
4. Configure read replicas if needed

### Performance Optimization

1. **Enable Caching**
   ```python
   # Add Redis for caching
   railway add redis
   ```

2. **Optimize Database**
   ```sql
   -- Add indexes for better performance
   CREATE INDEX idx_insights_created_at ON insights(created_at);
   CREATE INDEX idx_metrics_project_timestamp ON metrics(project_id, timestamp);
   ```

3. **Configure CDN**
   ```bash
   # Use Railway's CDN for static assets
   railway domain add your-domain.com
   ```

## 🔒 Security

### API Keys

- Never commit API keys to version control
- Use Railway's environment variables
- Rotate keys regularly
- Monitor API usage

### Database Security

- Use strong passwords
- Enable SSL connections
- Regular backups
- Access control

### Network Security

- Use HTTPS in production
- Configure CORS properly
- Rate limit API endpoints
- Monitor for suspicious activity

## 🚨 Troubleshooting

### Common Issues

**Deployment Failed**
```bash
# Check build logs
railway logs

# Verify environment variables
railway variables
```

**Database Connection Error**
```bash
# Test database connection
railway connect

# Check database status
railway status
```

**AI Service Not Working**
```bash
# Test API keys
curl -H "Authorization: Bearer $OPENAI_API_KEY" \
  https://api.openai.com/v1/models
```

### Debug Mode

Enable debug mode for detailed logging:

```bash
railway variables set DEBUG=true
railway variables set LOG_LEVEL=DEBUG
```

### Log Analysis

View application logs:

```bash
# Real-time logs
railway logs --follow

# Recent logs
railway logs --tail 100
```

## 📊 Monitoring and Alerting

### Set Up Alerts

Configure alerts for critical issues:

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

Set up log aggregation for better monitoring:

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

## 🔄 Updates and Maintenance

### Updating the Application

```bash
# Pull latest changes
git pull origin main

# Deploy updates
railway up
```

### Database Migrations

```bash
# Run migrations
railway run python -m alembic upgrade head
```

### Backup and Recovery

```bash
# Backup database
railway run pg_dump $DATABASE_URL > backup.sql

# Restore database
railway run psql $DATABASE_URL < backup.sql
```

## 📞 Support

### Getting Help

- **Discord**: [Join our community](https://discord.gg/railwaymonitor)
- **GitHub Issues**: [Report issues](https://github.com/stuffyoushouldautomate/railway-project-monitor/issues)
- **Email**: support@railwaymonitor.com
- **Documentation**: [Full docs](https://docs.railwaymonitor.com)

### Community Resources

- **Discord Community**: Real-time help and discussions
- **GitHub Discussions**: Feature requests and general questions
- **Documentation**: Comprehensive guides and references
- **Tutorials**: Step-by-step guides and examples

---

**Need more help?** Check out our [full documentation](https://docs.railwaymonitor.com) or [join our Discord community](https://discord.gg/railwaymonitor)!
