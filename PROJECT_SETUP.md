# LinkedIn Agent - Project Setup Guide

This guide will help you (or the Cursor AI agent) set up and run the LinkedIn Autonomous Posting Agent.

## Prerequisites

- Python 3.11+
- Node.js 18+
- Docker & Docker Compose
- Poetry (Python package manager)
- Git

## Quick Start (5 Minutes)

### 1. Clone and Setup

```bash
# Create project directory
mkdir linkedin-agent
cd linkedin-agent

# Initialize git
git init

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install Poetry
pip install poetry

# Initialize Poetry project
poetry init --no-interaction
```

### 2. Install Dependencies

Add this to `pyproject.toml`:

```toml
[tool.poetry]
name = "linkedin-agent"
version = "0.1.0"
description = "Autonomous LinkedIn posting agent"
authors = ["Your Name <your.email@example.com>"]

[tool.poetry.dependencies]
python = "^3.11"
langgraph = "^0.0.40"
langchain = "^0.1.0"
anthropic = "^0.18.0"
openai = "^1.12.0"
fastapi = "^0.109.0"
uvicorn = {extras = ["standard"], version = "^0.27.0"}
sqlalchemy = "^2.0.0"
alembic = "^1.13.0"
psycopg2-binary = "^2.9.0"
redis = "^5.0.0"
celery = "^5.3.0"
httpx = "^0.26.0"
pydantic = "^2.6.0"
pydantic-settings = "^2.1.0"
python-dotenv = "^1.0.0"
python-multipart = "^0.0.9"
python-jose = {extras = ["cryptography"], version = "^3.3.0"}
passlib = {extras = ["bcrypt"], version = "^1.7.4"}
python-json-logger = "^2.0.7"
prometheus-client = "^0.19.0"
arxiv = "^2.1.0"

[tool.poetry.group.dev.dependencies]
pytest = "^8.0.0"
pytest-asyncio = "^0.23.0"
pytest-cov = "^4.1.0"
black = "^24.0.0"
ruff = "^0.1.0"
mypy = "^1.8.0"
httpx-mock = "^0.10.0"

[build-system]
requires = ["poetry-core"]
build-backend = "poetry.core.masonry.api"
```

Then run:

```bash
poetry install
```

### 3. Environment Setup

Create `.env` file:

```bash
# Copy example
cp .env.example .env

# Edit with your values
nano .env
```

Required environment variables:

```bash
# Database
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/linkedin_agent
REDIS_URL=redis://localhost:6379/0

# APIs
ANTHROPIC_API_KEY=sk-ant-your-key-here
OPENAI_API_KEY=sk-your-key-here

# LinkedIn (get from developer portal)
LINKEDIN_CLIENT_ID=your-client-id
LINKEDIN_CLIENT_SECRET=your-client-secret
LINKEDIN_ACCESS_TOKEN=your-access-token

# Application
LOG_LEVEL=INFO
ENVIRONMENT=development
MAX_DRAFTS_PER_DAY=20
DISCOVERY_INTERVAL_HOURS=6

# Feature Flags
ENABLE_AUTO_PUBLISH=false
ENABLE_LEARNING_AGENT=true
```

### 4. Start Infrastructure

```bash
# Start PostgreSQL and Redis
docker-compose up -d

# Wait for services to be ready
sleep 5

# Run database migrations
poetry run alembic upgrade head

# Seed initial data (optional)
poetry run python scripts/seed_data.py
```

### 5. Run the Application

```bash
# Terminal 1 - API Server
poetry run uvicorn src.api.app:app --reload --port 8000

# Terminal 2 - Celery Worker
poetry run celery -A src.workers.celery_app worker --loglevel=info

# Terminal 3 - Celery Beat (Scheduler)
poetry run celery -A src.workers.celery_app beat --loglevel=info

# Terminal 4 - Frontend (in frontend/ directory)
cd frontend
npm install
npm run dev
```

## Project Structure

```
linkedin-agent/
├── .cursorrules              # Cursor AI rules
├── tasks.md                  # Implementation tasks
├── README.md                 # Project overview
├── PROJECT_SETUP.md          # This file
├── docker-compose.yml        # Dev environment
├── pyproject.toml           # Python dependencies
├── .env                     # Environment variables
├── .env.example             # Environment template
│
├── src/
│   ├── config.py            # Configuration
│   ├── main.py              # Entry point
│   ├── agents/              # LangGraph agents
│   ├── orchestration/       # Workflows
│   ├── integrations/        # External APIs
│   ├── models/              # Data models
│   ├── database/            # Database layer
│   ├── api/                 # REST API
│   ├── workers/             # Background tasks
│   └── utils/               # Utilities
│
├── frontend/                # React UI
├── tests/                   # Test suite
├── scripts/                 # Utility scripts
└── infrastructure/          # K8s configs
```

## Development Workflow

### Starting Fresh Each Day

```bash
# Pull latest changes
git pull

# Update dependencies
poetry install

# Start services
docker-compose up -d

# Run migrations
poetry run alembic upgrade head

# Start development servers (see step 5 above)
```

### Running Tests

```bash
# All tests
poetry run pytest

# With coverage
poetry run pytest --cov=src --cov-report=html

# Specific test file
poetry run pytest tests/unit/test_discovery_agent.py

# Watch mode (run tests on file changes)
poetry run ptw
```

### Code Quality

```bash
# Format code
poetry run black src tests

# Lint
poetry run ruff check src tests

# Type checking
poetry run mypy src

# Run all checks
poetry run black src tests && poetry run ruff check src tests && poetry run mypy src && poetry run pytest
```

### Database Operations

```bash
# Create new migration
poetry run alembic revision --autogenerate -m "description"

# Apply migrations
poetry run alembic upgrade head

# Rollback one migration
poetry run alembic downgrade -1

# Reset database
docker-compose down -v
docker-compose up -d
poetry run alembic upgrade head
```

### Debugging

```bash
# View logs
docker-compose logs -f postgres
docker-compose logs -f redis

# Access PostgreSQL
docker-compose exec postgres psql -U postgres -d linkedin_agent

# Access Redis CLI
docker-compose exec redis redis-cli

# Check Celery tasks
poetry run celery -A src.workers.celery_app inspect active
poetry run celery -A src.workers.celery_app inspect stats
```

## API Endpoints

Once running, access:

- **API Documentation**: http://localhost:8000/docs
- **Frontend**: http://localhost:3000
- **API Health**: http://localhost:8000/health

### Key Endpoints

```bash
# Get pending drafts
curl http://localhost:8000/api/drafts?status=pending

# Get draft details
curl http://localhost:8000/api/drafts/{id}

# Approve draft
curl -X POST http://localhost:8000/api/drafts/{id}/approve \
  -H "Content-Type: application/json" \
  -d '{"scheduled_time": "2026-01-08T10:00:00Z"}'

# Reject draft
curl -X POST http://localhost:8000/api/drafts/{id}/reject \
  -H "Content-Type: application/json" \
  -d '{"feedback": "Not relevant to my audience"}'

# Get analytics
curl http://localhost:8000/api/analytics/summary
```

## Testing the Complete Workflow

### Manual Testing

1. **Trigger Discovery**:
```bash
poetry run python -c "from src.agents.discovery_agent import DiscoveryAgent; import asyncio; asyncio.run(DiscoveryAgent().run())"
```

2. **Check Discovered Content**:
```bash
curl http://localhost:8000/api/content?status=discovered
```

3. **Trigger Analysis**:
```bash
curl -X POST http://localhost:8000/api/content/{id}/analyze
```

4. **Generate Draft**:
```bash
curl -X POST http://localhost:8000/api/content/{id}/generate-draft
```

5. **Review in UI**:
   - Open http://localhost:3000
   - View pending drafts
   - Approve/reject

6. **Check Publishing**:
```bash
curl http://localhost:8000/api/published?limit=10
```

### Automated Testing

```bash
# Run integration tests
poetry run pytest tests/integration/

# Run end-to-end test
poetry run pytest tests/e2e/test_complete_workflow.py -v
```

## Common Issues & Solutions

### Issue: Poetry install fails

```bash
# Clear cache
poetry cache clear pypi --all
rm -rf poetry.lock
poetry install
```

### Issue: Docker containers won't start

```bash
# Clean up
docker-compose down -v
docker system prune -a
docker-compose up -d
```

### Issue: Database connection error

```bash
# Check if PostgreSQL is running
docker-compose ps

# Check connection
docker-compose exec postgres pg_isready

# Restart PostgreSQL
docker-compose restart postgres
```

### Issue: LinkedIn API 401 Unauthorized

- Check if access token is expired (tokens expire after 60 days)
- Refresh token using OAuth flow
- Verify token has correct permissions

### Issue: LLM API rate limits

- Check current usage in API dashboard
- Reduce `MAX_DRAFTS_PER_DAY` in .env
- Implement longer delays between calls

### Issue: Celery tasks not running

```bash
# Check if Celery worker is running
poetry run celery -A src.workers.celery_app inspect active

# Check if Redis is accessible
docker-compose exec redis redis-cli ping

# Restart Celery
# Kill worker process and start again
```

## Monitoring

### Application Logs

```bash
# Tail application logs
tail -f logs/app.log

# Filter for errors
tail -f logs/app.log | grep ERROR

# View structured logs with jq
tail -f logs/app.log | jq '.'
```

### Metrics

Access Prometheus metrics at: http://localhost:8000/metrics

Key metrics to watch:
- `content_discovered_total` - Total content items found
- `draft_generation_seconds` - Time to generate drafts
- `pending_drafts_count` - Drafts awaiting approval
- `linkedin_api_errors_total` - LinkedIn API failures

## Getting LinkedIn API Access

### Step 1: Create LinkedIn App

1. Go to https://www.linkedin.com/developers/apps
2. Click "Create app"
3. Fill in app details:
   - App name: "LinkedIn Agent"
   - Company: Your company/personal
   - Privacy policy URL: Required
   - Logo: Upload logo
4. Click "Create app"

### Step 2: Get Credentials

1. Go to "Auth" tab
2. Copy Client ID and Client Secret
3. Add redirect URL: http://localhost:8000/auth/callback
4. Request these permissions:
   - `w_member_social` - Post on behalf of user
   - `r_basicprofile` - Read profile info

### Step 3: Get Access Token

Run the OAuth flow:

```bash
# Start OAuth server
poetry run python scripts/linkedin_oauth.py

# Open browser to
http://localhost:8000/auth/linkedin

# Follow prompts to authorize
# Copy access token and add to .env
```

## Production Deployment

See `infrastructure/kubernetes/README.md` for Kubernetes deployment.

Quick checklist:
- [ ] Set ENVIRONMENT=production
- [ ] Use production database
- [ ] Rotate all API keys
- [ ] Setup monitoring
- [ ] Configure backups
- [ ] Setup alerting
- [ ] Enable HTTPS
- [ ] Configure autoscaling
- [ ] Test disaster recovery

## Getting Help

- Check logs: `docker-compose logs -f`
- Check tasks.md for implementation status
- Review .cursorrules for coding standards
- Check PRD for requirements clarification

## Next Steps

After setup, follow tasks.md in order:
1. Complete Phase 1 (MVP) tasks
2. Test each component
3. Move to Phase 2 (Automation)
4. Continue through remaining phases

Good luck! 🚀