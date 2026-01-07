# Instructions for Cursor AI Agent

## 🎯 Mission
Build the LinkedIn Autonomous Posting Agent as an enterprise-grade, production-ready system that runs 24/7 in the background, discovering content, generating LinkedIn posts, and publishing them with human approval.

## 📋 What You Have
1. **PRD** (`linkedin_agent_prd` artifact) - Complete product requirements
2. **.cursorrules** - Development standards and architecture patterns
3. **tasks.md** - Detailed implementation roadmap with 150+ tasks
4. **PROJECT_SETUP.md** - Setup and development guide
5. **docker-compose.yml** - Development environment configuration

## 🚀 How to Proceed

### Phase 1: Foundation (Start Here)

#### Step 1: Project Initialization (30 minutes)
```bash
# Create project structure exactly as specified in .cursorrules
mkdir -p linkedin-agent/{src,tests,frontend,scripts,infrastructure}
cd linkedin-agent

# Initialize git
git init
git add .
git commit -m "Initial project structure"

# Setup Python with Poetry
poetry init --no-interaction
# Add dependencies from PROJECT_SETUP.md

# Create all directories from .cursorrules structure
mkdir -p src/{agents,orchestration,integrations,models,database,api,workers,utils}
mkdir -p src/api/{routes,schemas}
mkdir -p tests/{unit,integration,e2e}
```

**Success Criteria**: 
- ✅ All directories created
- ✅ pyproject.toml exists with dependencies
- ✅ Git repository initialized

#### Step 2: Environment Setup (1 hour)
```bash
# Create .env from template in PROJECT_SETUP.md
# Setup docker-compose
# Start infrastructure
docker-compose up -d

# Verify services
docker-compose ps  # All should be "Up"
```

**Success Criteria**:
- ✅ PostgreSQL accessible on localhost:5432
- ✅ Redis accessible on localhost:6379
- ✅ docker-compose ps shows all services healthy

#### Step 3: Database Layer (4 hours)
Implement tasks 1.2.1 through 1.2.4 from tasks.md:

1. Create `src/database/base.py`:
```python
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from src.config import settings

engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

2. Create all models in `src/models/` as specified in .cursorrules
3. Setup Alembic migrations
4. Write tests for repositories

**Success Criteria**:
- ✅ `alembic upgrade head` creates all tables
- ✅ Can insert and query data
- ✅ All repository tests pass

#### Step 4: LLM Integration (3 hours)
Implement tasks 1.3.1 through 1.3.4:

```python
# src/integrations/llm.py
import anthropic
from typing import Optional, List
import os

class ClaudeClient:
    def __init__(self):
        self.client = anthropic.Anthropic(
            api_key=os.getenv("ANTHROPIC_API_KEY")
        )
    
    async def generate(
        self, 
        prompt: str, 
        max_tokens: int = 1000,
        temperature: float = 0.7
    ) -> str:
        """Generate text using Claude."""
        message = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}],
            temperature=temperature
        )
        return message.content[0].text
```

**Success Criteria**:
- ✅ Can generate text from Claude API
- ✅ Error handling works
- ✅ Fallback to GPT-4 works
- ✅ All tests pass

### Phase 2: Agents (Days 5-13)

Implement each agent following this pattern:

```python
# src/agents/base_agent.py
from abc import ABC, abstractmethod
import logging

logger = logging.getLogger(__name__)

class BaseAgent(ABC):
    """Base class for all agents."""
    
    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)
    
    @abstractmethod
    async def run(self, state: dict) -> dict:
        """Execute agent logic."""
        pass
    
    async def _handle_error(self, error: Exception, state: dict) -> dict:
        """Handle errors gracefully."""
        self.logger.error(f"Error in {self.__class__.__name__}: {error}")
        state["error"] = str(error)
        state["status"] = "failed"
        return state
```

Then implement each specific agent:
1. **DiscoveryAgent** (Tasks 1.4.1-1.4.5)
2. **AnalysisAgent** (Tasks 1.5.1-1.5.4)
3. **GenerationAgent** (Tasks 1.6.1-1.6.4)

**Success Criteria per Agent**:
- ✅ Agent implements BaseAgent
- ✅ Agent has comprehensive error handling
- ✅ Agent has >80% test coverage
- ✅ Agent integrates with LLM properly
- ✅ Agent updates database correctly

### Phase 3: Approval Interface (Days 14-17)

1. **Backend API** (Tasks 1.7.1-1.7.3):
```python
# src/api/app.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="LinkedIn Agent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health():
    return {"status": "healthy"}
```

2. **React Frontend** (Tasks 1.7.4-1.7.6):
```typescript
// frontend/src/App.tsx
import React, { useEffect, useState } from 'react';
import { DraftList } from './components/DraftList';

function App() {
  const [drafts, setDrafts] = useState([]);
  
  useEffect(() => {
    fetch('http://localhost:8000/api/drafts')
      .then(res => res.json())
      .then(data => setDrafts(data));
  }, []);
  
  return <DraftList drafts={drafts} />;
}
```

**Success Criteria**:
- ✅ API returns correct data
- ✅ Frontend displays drafts
- ✅ Can approve/reject from UI
- ✅ All API tests pass

### Phase 4: Orchestration (Days 18-20)

Implement LangGraph workflow:

```python
# src/orchestration/graph.py
from langgraph.graph import StateGraph, END
from src.orchestration.state import AgentState
from src.orchestration.nodes import (
    discovery_node,
    analysis_node,
    generation_node,
    await_approval_node,
    publishing_node
)

def create_workflow() -> StateGraph:
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("discover", discovery_node)
    workflow.add_node("analyze", analysis_node)
    workflow.add_node("generate", generation_node)
    workflow.add_node("await_approval", await_approval_node)
    workflow.add_node("publish", publishing_node)
    
    # Add edges
    workflow.add_edge("discover", "analyze")
    workflow.add_edge("analyze", "generate")
    workflow.add_edge("generate", "await_approval")
    workflow.add_conditional_edges(
        "await_approval",
        lambda state: state["approval_status"],
        {
            "approved": "publish",
            "rejected": END,
            "pending": "await_approval"
        }
    )
    workflow.add_edge("publish", END)
    
    workflow.set_entry_point("discover")
    
    return workflow.compile()
```

**Success Criteria**:
- ✅ Graph compiles successfully
- ✅ Can execute complete workflow
- ✅ State persists across steps
- ✅ Can resume from any step
- ✅ Integration tests pass

### Phase 5: Background Workers (Day 21)

```python
# src/workers/celery_app.py
from celery import Celery
from src.config import settings

celery_app = Celery(
    "linkedin_agent",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

celery_app.conf.beat_schedule = {
    "discover-content": {
        "task": "src.workers.tasks.discover_content",
        "schedule": 6 * 60 * 60,  # Every 6 hours
    }
}

# src/workers/tasks.py
from src.workers.celery_app import celery_app
from src.orchestration.graph import create_workflow

@celery_app.task
def discover_content():
    """Periodic content discovery task."""
    workflow = create_workflow()
    result = workflow.invoke({"status": "init"})
    return result
```

**Success Criteria**:
- ✅ Celery worker starts
- ✅ Tasks execute on schedule
- ✅ Can monitor task status

## 🔑 Critical Implementation Rules

### 1. Always Follow This Order
Execute tasks in EXACT order from tasks.md. Each task has dependencies that must be complete first.

### 2. Test-Driven Development
```python
# ALWAYS write test first, then implement
def test_discovery_agent_fetches_arxiv():
    """Test before implementation."""
    agent = DiscoveryAgent()
    result = await agent.discover()
    assert len(result) > 0

# Then implement
class DiscoveryAgent(BaseAgent):
    async def discover(self):
        # Implementation
        pass
```

### 3. Error Handling is Mandatory
```python
# BAD - No error handling
async def fetch_content(url: str):
    response = await httpx.get(url)
    return response.json()

# GOOD - Comprehensive error handling
async def fetch_content(url: str) -> Optional[dict]:
    for attempt in range(3):
        try:
            response = await httpx.get(url, timeout=30)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            logger.warning(f"Attempt {attempt + 1} failed: {e}")
            if attempt == 2:
                raise
            await asyncio.sleep(2 ** attempt)
    return None
```

### 4. Logging is Mandatory
```python
# Every significant operation must log
logger.info(
    "Content discovered",
    extra={
        "content_id": content.id,
        "source": source.name,
        "relevance_score": score
    }
)
```

### 5. Type Hints Everywhere
```python
# BAD
def process(data):
    return data["result"]

# GOOD
def process(data: dict[str, Any]) -> str:
    return data["result"]
```

### 6. Commit After Each Task
```bash
git add .
git commit -m "feat: implement discovery agent ArXiv integration (Task 1.4.1)"
```

## 🎯 Success Metrics

Track these as you build:

### Development Progress
- [ ] All Phase 1 tasks complete (Tasks 1.1.1 - 1.10.4)
- [ ] Test coverage >80% for each component
- [ ] All tests passing
- [ ] No critical bugs
- [ ] Documentation up to date

### System Functionality
- [ ] Can discover content from ArXiv and Hacker News
- [ ] Can analyze content and score relevance
- [ ] Can generate LinkedIn posts
- [ ] Approval UI works
- [ ] Can publish to LinkedIn (Phase 2)
- [ ] System runs 24/7 without intervention (Phase 2+)

### Quality Metrics
- [ ] All code follows .cursorrules standards
- [ ] Type hints on all functions
- [ ] Comprehensive error handling
- [ ] Structured logging throughout
- [ ] API documentation complete

## ⚠️ Common Pitfalls to Avoid

1. **Don't skip tests** - Every agent needs unit tests
2. **Don't hard-code** - Use environment variables
3. **Don't ignore errors** - Every external call needs try-except
4. **Don't forget logging** - Log at INFO level for operations
5. **Don't skip type hints** - Use type hints everywhere
6. **Don't commit secrets** - Always use .env
7. **Don't make blocking calls** - Use async/await consistently
8. **Don't ignore dependencies** - Complete tasks in order

## 🐛 When Things Go Wrong

### If a task is blocked:
1. Check if all dependency tasks are complete
2. Review error logs
3. Check docker-compose services are healthy
4. Verify environment variables are set
5. Ask for clarification if requirements unclear

### If tests fail:
1. Read the test error message carefully
2. Check database state
3. Verify mock data is correct
4. Add debug logging
5. Run test in isolation

### If API calls fail:
1. Check API key is valid
2. Check rate limits
3. Verify request format
4. Add retry logic
5. Test with smaller payload

## 📝 Documentation Requirements

Update these as you build:
- **README.md** - Overview and quick start
- **API docs** - OpenAPI/Swagger for all endpoints
- **Agent docs** - Document each agent's purpose and usage
- **Deployment docs** - How to deploy to production
- **Troubleshooting** - Common issues and solutions

## 🎬 Getting Started NOW

1. **Read the PRD** - Understand what we're building
2. **Review .cursorrules** - Understand coding standards
3. **Start with Task 1.1.1** - Initialize project structure
4. **Work sequentially** - Complete tasks in order
5. **Test continuously** - Run tests after each task
6. **Commit frequently** - Small, incremental commits
7. **Ask questions** - If anything is unclear

## 🏁 Definition of Done

A task is complete when:
- ✅ Implementation matches specification
- ✅ All tests pass (>80% coverage)
- ✅ Code follows .cursorrules standards
- ✅ Error handling implemented
- ✅ Logging added
- ✅ Documentation updated
- ✅ Committed to git
- ✅ Task marked complete in tasks.md

## 📞 Support

If you need clarification:
- Check PRD for requirements
- Check .cursorrules for code standards
- Check PROJECT_SETUP.md for setup issues
- Check tasks.md for task details

## 🚀 Let's Build!

You have everything you need:
- ✅ Complete PRD with all requirements
- ✅ Detailed .cursorrules with patterns and examples
- ✅ 150+ specific tasks broken down
- ✅ Setup guide with commands
- ✅ Docker environment ready

**Start with Task 1.1.1 and work your way through systematically.**

**Remember**: Quality over speed. Build it right the first time. Test everything. Handle all errors. Log everything.

Good luck! 🎯