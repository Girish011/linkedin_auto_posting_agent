# LinkedIn Autonomous Posting Agent

> An enterprise-grade AI agent system that automatically discovers tech news and research papers, generates thoughtful LinkedIn posts with your unique voice, and publishes them with human approval. Runs 24/7 in the background.

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

## 🎯 What It Does

This autonomous agent system:
1. **Monitors** tech news (Hacker News, TechCrunch) and research papers (ArXiv) 24/7
2. **Analyzes** content for relevance to your interests and expertise
3. **Generates** original LinkedIn posts with your authentic voice and insights
4. **Seeks your approval** through a beautiful web interface
5. **Publishes** approved posts at optimal times
6. **Learns** from your feedback to improve over time

## ✨ Key Features

- 🤖 **Fully Autonomous**: Runs in background without manual intervention
- 🎨 **Your Voice**: Maintains your authentic writing style
- 📊 **Smart Analysis**: Uses Claude AI to extract insights and generate commentary
- ✅ **Human-in-Loop**: You approve every post before publishing
- 📈 **Continuous Learning**: Adapts to your preferences over time
- 🔄 **Reliable**: Automatic recovery from failures, 99%+ uptime
- 📱 **Mobile-Friendly**: Approve drafts from any device
- 📊 **Analytics**: Track engagement and optimize performance

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     LangGraph Orchestration                  │
│            (State Management & Workflow Control)             │
└─────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        ▼                     ▼                     ▼
┌───────────────┐    ┌────────────────┐    ┌──────────────┐
│   Discovery   │───▶│    Analysis    │───▶│  Generation  │
│     Agent     │    │     Agent      │    │    Agent     │
│               │    │                │    │              │
│ • ArXiv       │    │ • Relevance    │    │ • Draft      │
│ • HackerNews  │    │ • Key Findings │    │ • Formatting │
│ • TechCrunch  │    │ • Scoring      │    │ • Hashtags   │
└───────────────┘    └────────────────┘    └──────────────┘
        │                     │                     │
        └─────────────────────┴─────────────────────┘
                              │
                    ┌─────────▼─────────┐
                    │   PostgreSQL DB    │
                    │  + Vector Store    │
                    └─────────┬─────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        ▼                     ▼                     ▼
┌──────────────┐    ┌─────────────────┐    ┌──────────────┐
│  Approval    │    │   Publishing    │    │   Learning   │
│     UI       │    │     Agent       │    │    Agent     │
│              │    │                 │    │              │
│ • Review     │    │ • LinkedIn API  │    │ • Feedback   │
│ • Edit       │    │ • Scheduling    │    │ • Adaptation │
│ • Schedule   │    │ • Confirmation  │    │ • Filtering  │
└──────────────┘    └─────────────────┘    └──────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker & Docker Compose
- Poetry (Python package manager)

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/linkedin-agent.git
cd linkedin-agent

# Install dependencies
poetry install

# Setup environment
cp .env.example .env
# Edit .env with your API keys

# Start infrastructure
docker-compose up -d

# Run database migrations
poetry run alembic upgrade head

# Start the application
poetry run uvicorn src.api.app:app --reload &
poetry run celery -A src.workers.celery_app worker --loglevel=info &
poetry run celery -A src.workers.celery_app beat --loglevel=info &

# Start frontend
cd frontend && npm install && npm run dev
```

Visit http://localhost:3000 to access the approval interface!

For detailed setup instructions, see [PROJECT_SETUP.md](PROJECT_SETUP.md).

## 📖 Documentation

- **[PRD](docs/PRD.md)** - Complete product requirements
- **[PROJECT_SETUP.md](PROJECT_SETUP.md)** - Setup and development guide
- **[tasks.md](tasks.md)** - Implementation roadmap
- **[.cursorrules](.cursorrules)** - Development standards
- **[CURSOR_AGENT_INSTRUCTIONS.md](CURSOR_AGENT_INSTRUCTIONS.md)** - AI agent instructions
- **[API Documentation](http://localhost:8000/docs)** - OpenAPI/Swagger docs

## 🎯 Usage

### Approve Drafts

1. Open http://localhost:3000
2. Review pending drafts with source materials
3. Edit if needed to add your personal touch
4. Approve and schedule for optimal time
5. System publishes automatically

### Monitor Performance

```bash
# Check system status
curl http://localhost:8000/health

# View pending drafts
curl http://localhost:8000/api/drafts?status=pending

# View published posts
curl http://localhost:8000/api/published

# Check analytics
curl http://localhost:8000/api/analytics/summary
```

### Configure Sources

Edit content sources in the database or via API:

```python
from src.database.repositories import ContentRepository
from src.models.content import ContentSource

repo = ContentRepository(db)
repo.create_source(
    name="Custom RSS Feed",
    type="rss",
    url="https://example.com/feed.xml",
    config={"keywords": ["AI", "machine learning"]}
)
```

## 🧪 Testing

```bash
# Run all tests
poetry run pytest

# Run with coverage
poetry run pytest --cov=src --cov-report=html

# Run specific test suite
poetry run pytest tests/unit/
poetry run pytest tests/integration/
poetry run pytest tests/e2e/

# Run tests in watch mode
poetry run ptw
```

## 🔧 Configuration

Key configuration options in `.env`:

```bash
# How often to check for new content (hours)
DISCOVERY_INTERVAL_HOURS=6

# Maximum drafts to generate per day
MAX_DRAFTS_PER_DAY=20

# Minimum relevance score to generate draft (0-10)
MIN_RELEVANCE_SCORE=7.0

# Auto-publish approved posts (true/false)
ENABLE_AUTO_PUBLISH=false

# Enable learning from feedback (true/false)
ENABLE_LEARNING_AGENT=true

# LinkedIn posting hours (UTC)
OPTIMAL_POSTING_HOURS=9,12,15,18
```

## 📊 Monitoring

Access monitoring dashboards:

- **Application Metrics**: http://localhost:8000/metrics
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3001 (admin/admin)
- **PgAdmin**: http://localhost:5050 (admin@linkedin-agent.local/admin)
- **Redis Commander**: http://localhost:8081

## 🏗️ Architecture Decisions

### Why LangGraph?
- **State Management**: Built-in persistence and checkpointing
- **Resumability**: Can recover from any point of failure
- **Composability**: Easy to add new agents and workflows
- **Observability**: Built-in logging and tracing

### Why PostgreSQL?
- **Reliability**: ACID compliance for critical data
- **Rich Queries**: Complex filtering and analytics
- **Scalability**: Handles millions of content items
- **Vector Support**: Built-in similarity search (pgvector)

### Why Claude AI?
- **Quality**: Best-in-class long-form text generation
- **Context**: 200K token context window for analysis
- **Reliability**: Consistent performance and uptime
- **Safety**: Built-in content moderation

## 🔐 Security

- API keys stored in environment variables
- Database credentials in secrets
- HTTPS for all external communications
- Rate limiting on all endpoints
- Input validation and sanitization
- Audit logging for all published content

## 🚢 Deployment

### Docker

```bash
# Build image
docker build -t linkedin-agent .

# Run container
docker run -p 8000:8000 --env-file .env linkedin-agent
```

### Kubernetes

```bash
# Deploy with Helm
helm install linkedin-agent ./infrastructure/helm/linkedin-agent

# Check status
kubectl get pods -l app=linkedin-agent
```

For detailed deployment instructions, see [infrastructure/kubernetes/README.md](infrastructure/kubernetes/README.md).

## 📈 Roadmap

### Phase 1: MVP (Weeks 1-3) ✅
- [x] Content discovery from ArXiv and Hacker News
- [x] AI-powered content analysis
- [x] LinkedIn post generation
- [x] Approval interface
- [x] Basic workflow orchestration

### Phase 2: Automation (Weeks 4-5) 🚧
- [ ] LinkedIn API integration
- [ ] Automated publishing
- [ ] Post scheduling
- [ ] Email notifications
- [ ] Retry and error handling

### Phase 3: Intelligence (Weeks 6-8) 📋
- [ ] Learning from feedback
- [ ] Style adaptation
- [ ] Engagement tracking
- [ ] Content similarity detection
- [ ] A/B testing

### Phase 4: Scale (Weeks 9-10) 📋
- [ ] Additional content sources
- [ ] Multi-platform support
- [ ] Mobile app
- [ ] Advanced analytics
- [ ] Collaborative features

## 🤝 Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for details.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Anthropic** - Claude AI API
- **LangChain** - LangGraph orchestration framework
- **FastAPI** - High-performance API framework
- **React** - Frontend UI framework

## 📞 Support

- **Documentation**: Check docs/ directory
- **Issues**: GitHub Issues
- **Discussions**: GitHub Discussions
- **Email**: support@linkedin-agent.dev

## 🌟 Star History

If you find this project useful, please consider giving it a star! ⭐

---

**Built with ❤️ for thought leaders who want to maintain consistent LinkedIn presence without the daily grind.**