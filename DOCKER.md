# Docker Development Environment

This guide explains how to use Docker for local development of the LinkedIn Autonomous Posting Agent.

## Prerequisites

- Docker Desktop (or Docker Engine + Docker Compose)
- At least 4GB of available RAM
- Ports available: 5432, 6379, 5050, 8000, 8081, 9090, 3001

## Quick Start

### 1. Start Infrastructure Services

Start only the infrastructure services (PostgreSQL, Redis, PgAdmin):

```bash
docker-compose up -d
```

This will start:
- **PostgreSQL** on port 5432
- **Redis** on port 6379
- **PgAdmin** on port 5050 (web UI for database management)
- **Redis Commander** on port 8081 (web UI for Redis)
- **Prometheus** on port 9090 (metrics)
- **Grafana** on port 3001 (dashboards)

### 2. Verify Services

Check that all services are running:

```bash
docker-compose ps
```

All services should show "Up" status.

### 3. Access Services

- **PgAdmin**: http://localhost:5050
  - Email: `admin@linkedin-agent.local`
  - Password: `admin`
  - Add server: Host `postgres`, Port `5432`, User `postgres`, Password `postgres`

- **Redis Commander**: http://localhost:8081

- **Grafana**: http://localhost:3001
  - Username: `admin`
  - Password: `admin`

- **Prometheus**: http://localhost:9090

### 4. Run Application Locally

With infrastructure running, run the application locally using Poetry:

```bash
# Install dependencies
poetry install

# Run database migrations
poetry run alembic upgrade head

# Start API server
poetry run uvicorn src.api.app:app --reload --port 8000
```

## Development with Docker

To run the entire application stack in Docker (including app, workers):

```bash
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up
```

This will start:
- All infrastructure services
- API server (with hot reload)
- Celery worker
- Celery beat scheduler

## Production Build

Build the production Docker image:

```bash
docker build -t linkedin-agent:latest .
```

Run the production container:

```bash
docker run -d \
  --name linkedin-agent \
  -p 8000:8000 \
  --env-file .env \
  linkedin-agent:latest
```

## Common Commands

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f postgres
docker-compose logs -f redis
```

### Stop Services

```bash
# Stop all services
docker-compose down

# Stop and remove volumes (clean slate)
docker-compose down -v
```

### Restart a Service

```bash
docker-compose restart postgres
```

### Access Database

```bash
# Using psql
docker-compose exec postgres psql -U postgres -d linkedin_agent

# Using Docker
docker-compose exec postgres psql -U postgres -d linkedin_agent
```

### Access Redis CLI

```bash
docker-compose exec redis redis-cli
```

### Run Database Migrations

```bash
# From host machine
poetry run alembic upgrade head

# Or from within a container
docker-compose exec app poetry run alembic upgrade head
```

## Troubleshooting

### Port Already in Use

If a port is already in use, you can:

1. Stop the conflicting service
2. Change the port mapping in `docker-compose.yml`

Example: Change PostgreSQL port from 5432 to 5433:
```yaml
ports:
  - "5433:5432"
```

### Services Won't Start

1. Check Docker is running: `docker ps`
2. Check logs: `docker-compose logs`
3. Check disk space: `docker system df`
4. Restart Docker Desktop

### Database Connection Issues

1. Ensure PostgreSQL is healthy: `docker-compose ps postgres`
2. Check connection string in `.env`: `DATABASE_URL=postgresql://postgres:postgres@localhost:5432/linkedin_agent`
3. Wait for health check to pass (may take 10-30 seconds on first start)

### Reset Everything

```bash
# Stop and remove all containers, networks, and volumes
docker-compose down -v

# Remove all unused Docker resources
docker system prune -a

# Start fresh
docker-compose up -d
```

## Environment Variables

Create a `.env` file (copy from `.env.example`) with your configuration. The Docker Compose files will automatically use these variables.

For services running in Docker, use service names as hosts:
- Database: `postgres:5432` (not `localhost:5432`)
- Redis: `redis:6379` (not `localhost:6379`)

## Volumes

Data is persisted in Docker volumes:
- `postgres_data`: Database data
- `redis_data`: Redis data
- `pgadmin_data`: PgAdmin settings
- `prometheus_data`: Prometheus metrics
- `grafana_data`: Grafana dashboards

To backup data:
```bash
docker run --rm -v linkedin-agent_postgres_data:/data -v $(pwd):/backup alpine tar czf /backup/postgres_backup.tar.gz /data
```

## Health Checks

All services have health checks configured. Check service health:

```bash
docker-compose ps
```

Services show as "healthy" when ready.

## Next Steps

After starting the infrastructure:

1. Run database migrations: `poetry run alembic upgrade head`
2. Seed initial data (if available): `poetry run python scripts/seed_data.py`
3. Start the application: `poetry run uvicorn src.api.app:app --reload`
4. Access the API: http://localhost:8000/docs
