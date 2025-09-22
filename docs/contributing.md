# Railway Project Monitor - Contributing Guide

## 🤝 How to Contribute

We welcome contributions from the community! This guide will help you get started contributing to Railway Project Monitor.

## 🚀 Getting Started

### Prerequisites

- Node.js 18+
- Python 3.11+
- Git
- Railway CLI
- Docker (optional)

### Development Setup

1. **Fork and Clone**
   ```bash
   git clone https://github.com/stuffyoushouldautomate/railway-project-monitor.git
   cd railway-project-monitor
   ```

2. **Install Dependencies**
   ```bash
   # Frontend
   cd frontend
   npm install
   
   # Backend
   cd ../backend
   pip install -r requirements.txt
   ```

3. **Set Up Environment**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. **Run Development Server**
   ```bash
   # Terminal 1 - Frontend
   cd frontend
   npm start
   
   # Terminal 2 - Backend
   cd backend
   python app.py
   ```

## 📝 Types of Contributions

### Bug Reports

Found a bug? Please report it!

**Before reporting:**
1. Check existing issues
2. Try to reproduce the bug
3. Gather relevant information

**Bug Report Template:**
```markdown
**Bug Description**
Brief description of the bug

**Steps to Reproduce**
1. Go to '...'
2. Click on '...'
3. See error

**Expected Behavior**
What should happen

**Actual Behavior**
What actually happens

**Environment**
- OS: [e.g., macOS, Windows, Linux]
- Browser: [e.g., Chrome, Firefox]
- Version: [e.g., 1.0.0]

**Screenshots**
If applicable, add screenshots

**Additional Context**
Any other relevant information
```

### Feature Requests

Have an idea for a new feature?

**Feature Request Template:**
```markdown
**Feature Description**
Brief description of the feature

**Problem**
What problem does this solve?

**Proposed Solution**
How should this be implemented?

**Alternatives**
Other solutions you've considered

**Additional Context**
Any other relevant information
```

### Code Contributions

Want to contribute code? Here's how:

1. **Create a Branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make Changes**
   - Write clean, readable code
   - Add tests for new functionality
   - Update documentation

3. **Test Your Changes**
   ```bash
   # Frontend tests
   cd frontend
   npm test
   
   # Backend tests
   cd backend
   python -m pytest tests/
   ```

4. **Commit Changes**
   ```bash
   git add .
   git commit -m "feat: add new feature"
   ```

5. **Push and Create PR**
   ```bash
   git push origin feature/your-feature-name
   ```

## 🏗️ Project Structure

```
railway-project-monitor/
├── frontend/                 # React frontend
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── context/         # React context
│   │   └── ...
│   ├── package.json
│   └── ...
├── backend/                  # Python backend
│   ├── services/            # Business logic
│   ├── models/             # Data models
│   ├── tests/              # Tests
│   ├── app.py              # FastAPI app
│   └── requirements.txt
├── docs/                    # Documentation
├── .github/                 # GitHub workflows
├── railway.json            # Railway config
├── Dockerfile             # Docker config
└── README.md
```

## 🧪 Testing

### Frontend Testing

```bash
cd frontend
npm test                    # Run tests
npm run test:coverage      # Run with coverage
npm run test:watch         # Watch mode
```

### Backend Testing

```bash
cd backend
python -m pytest tests/    # Run tests
python -m pytest tests/ -v # Verbose output
python -m pytest tests/ --cov # With coverage
```

### Integration Testing

```bash
# Test full stack
docker-compose up --build
npm run test:integration
```

## 📚 Code Style

### Frontend (React/TypeScript)

- Use TypeScript for all new code
- Follow React best practices
- Use functional components with hooks
- Implement proper error handling
- Add PropTypes or TypeScript interfaces

**Example:**
```typescript
interface Props {
  title: string;
  onClose: () => void;
}

const Modal: React.FC<Props> = ({ title, onClose }) => {
  return (
    <div className="modal">
      <h2>{title}</h2>
      <button onClick={onClose}>Close</button>
    </div>
  );
};
```

### Backend (Python)

- Follow PEP 8 style guide
- Use type hints
- Add docstrings for functions/classes
- Use async/await for I/O operations
- Implement proper error handling

**Example:**
```python
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

async def get_project_status(project_id: str) -> Optional[Dict[str, Any]]:
    """
    Get the current status of a Railway project.
    
    Args:
        project_id: The Railway project ID
        
    Returns:
        Project status information or None if not found
        
    Raises:
        HTTPException: If the project cannot be accessed
    """
    try:
        # Implementation here
        pass
    except Exception as e:
        logger.error(f"Error getting project status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
```

## 🔧 Development Tools

### Recommended VS Code Extensions

- Python
- TypeScript and JavaScript Language Features
- ESLint
- Prettier
- GitLens
- Railway

### Git Hooks

Set up pre-commit hooks:

```bash
# Install pre-commit
pip install pre-commit

# Install hooks
pre-commit install
```

### Linting

```bash
# Frontend
cd frontend
npm run lint
npm run lint:fix

# Backend
cd backend
flake8 .
black .
isort .
```

## 📖 Documentation

### Writing Documentation

- Use clear, concise language
- Include code examples
- Add screenshots for UI changes
- Update API documentation for backend changes

### Documentation Structure

- `README.md` - Project overview
- `docs/setup.md` - Setup instructions
- `docs/api.md` - API reference
- `docs/troubleshooting.md` - Common issues
- `docs/contributing.md` - This file

## 🚀 Release Process

### Versioning

We use [Semantic Versioning](https://semver.org/):

- `MAJOR` - Breaking changes
- `MINOR` - New features (backward compatible)
- `PATCH` - Bug fixes (backward compatible)

### Release Checklist

- [ ] Update version numbers
- [ ] Update CHANGELOG.md
- [ ] Run full test suite
- [ ] Update documentation
- [ ] Create release notes
- [ ] Tag release
- [ ] Deploy to Railway

## 🐛 Debugging

### Frontend Debugging

```bash
# Enable debug mode
REACT_APP_DEBUG=true npm start

# Use React DevTools
# Install browser extension
```

### Backend Debugging

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Use debugger
import pdb; pdb.set_trace()
```

### Database Debugging

```bash
# Connect to database
railway connect

# Check tables
\dt

# Check data
SELECT * FROM projects LIMIT 5;
```

## 🤔 FAQ

### How do I add a new AI provider?

1. Add provider to `backend/services/ai_service.py`
2. Update environment variables
3. Add UI configuration
4. Update documentation

### How do I add a new monitoring metric?

1. Add metric to `backend/services/monitoring_service.py`
2. Update database schema
3. Add API endpoint
4. Update frontend dashboard

### How do I add a new API endpoint?

1. Add route to `backend/app.py`
2. Add request/response models
3. Add tests
4. Update API documentation

## 📞 Getting Help

- **Discord**: [Join our community](https://discord.gg/railwaymonitor)
- **GitHub Issues**: [Ask questions](https://github.com/stuffyoushouldautomate/railway-project-monitor/issues)
- **Email**: contributors@railwaymonitor.com

## 📄 License

By contributing, you agree that your contributions will be licensed under the MIT License.

## 🙏 Recognition

Contributors will be recognized in:
- README.md contributors section
- Release notes
- Discord community

---

**Thank you for contributing to Railway Project Monitor!** 🎉
