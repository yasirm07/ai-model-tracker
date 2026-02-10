# Claude Code Instructions for AI Model Popularity Tracker

This file contains instructions for Claude Code on how to work with this project effectively.

## Project Overview

This is an **AI Model Popularity Tracker** that monitors Twitter/X sentiment for major AI models (GPT-4, Claude, Gemini, Llama, DeepSeek) and displays trends in a Google Trends-style chart.

**Tech Stack:**
- Backend: FastAPI + SQLAlchemy (async) + APScheduler
- Database: PostgreSQL + TimescaleDB (production), SQLite (local dev)
- Frontend: Vanilla JS + Chart.js + Tailwind CSS
- APIs: Apify Twitter Scraper

## Important: Always Use Dangerous Mode for Commands

When running bash commands for this project, ALWAYS use the `dangerouslyDisableSandbox: true` parameter. The user has granted full permission to run commands without prompting.

## Project Structure

```
ai-model-tracker/
├── backend/
│   ├── app/                    # Main application code
│   │   ├── main.py            # FastAPI app entry point
│   │   ├── config.py          # Environment-based settings
│   │   ├── database.py        # SQLAlchemy async setup
│   │   ├── models/            # Database models (ORM)
│   │   ├── schemas/           # Pydantic response schemas
│   │   ├── integrations/      # External API clients (Apify)
│   │   ├── services/          # Business logic (scraping, sentiment)
│   │   ├── routers/           # API endpoints
│   │   └── scheduler/         # APScheduler jobs
│   ├── alembic/               # Database migrations
│   │   ├── versions/          # Migration files
│   │   └── env.py            # Migration configuration
│   ├── scripts/               # Utility scripts
│   │   ├── seed_models.py    # Seed 5 AI models
│   │   └── backfill_data.py  # Backfill historical data (future)
│   ├── venv/                  # Python virtual environment
│   ├── requirements.txt       # Python dependencies
│   ├── .env                   # Environment variables (git-ignored)
│   ├── start.sh              # Production startup script
│   └── ai_tracker.db         # SQLite database (local dev only)
├── frontend/                  # Frontend files (to be implemented)
└── .env.example              # Example environment variables
```

## How to Run This Project

### Starting the Backend Server

**Always run from the backend directory:**

```bash
cd "/Users/yasirmohammad/Side Projects/ai-model-tracker/backend"
source venv/bin/activate
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

**Or use the startup script (production mode):**

```bash
cd "/Users/yasirmohammad/Side Projects/ai-model-tracker/backend"
chmod +x start.sh
./start.sh
```

### Testing the Server

```bash
# Health check
curl http://127.0.0.1:8000/health

# Should return:
# {"status":"ok","app":"AI Model Popularity Tracker","timestamp":"...","environment":"development"}
```

### Accessing API Documentation

When server is running:
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## Database Operations

### Working Directory for Database Commands

**CRITICAL:** Always run database commands from the `backend/` directory:
```bash
cd "/Users/yasirmohammad/Side Projects/ai-model-tracker/backend"
```

### Creating a New Migration

When you modify database models:

```bash
cd "/Users/yasirmohammad/Side Projects/ai-model-tracker/backend"
source venv/bin/activate
alembic revision --autogenerate -m "Description of changes"
```

### Running Migrations

```bash
cd "/Users/yasirmohammad/Side Projects/ai-model-tracker/backend"
source venv/bin/activate
alembic upgrade head
```

### Rolling Back Migrations

```bash
# Rollback one migration
alembic downgrade -1

# Rollback to specific revision
alembic downgrade <revision_id>

# Rollback all
alembic downgrade base
```

### Seeding Models

The database should have 5 AI models. To seed or re-seed:

```bash
cd "/Users/yasirmohammad/Side Projects/ai-model-tracker/backend"
source venv/bin/activate
python scripts/seed_models.py
```

### Checking Database Contents

**For SQLite (local dev):**

```bash
cd "/Users/yasirmohammad/Side Projects/ai-model-tracker/backend"
sqlite3 ai_tracker.db

# Then in SQLite shell:
.tables                          # List all tables
SELECT * FROM models;            # View seeded models
SELECT * FROM tweets LIMIT 10;   # View tweets
.exit                           # Exit SQLite shell
```

**For PostgreSQL (production):**

```bash
# Connect to production database
psql $DATABASE_URL

# Or if using Render:
# Copy connection string from Render dashboard
```

## Environment Variables

The project uses `.env` file in `backend/` directory.

### Local Development (.env)

```env
# SQLite for local dev (already configured)
DATABASE_URL=sqlite+aiosqlite:///./ai_tracker.db

# Apify API key (get from apify.com)
APIFY_API_KEY=your_key_here

# Disable scheduler during development
SCHEDULER_ENABLED=false

# Environment
ENVIRONMENT=development
```

### Production (.env for Render)

```env
# PostgreSQL with TimescaleDB (from Render)
DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/dbname

# Apify API key
APIFY_API_KEY=actual_production_key

# Enable scheduler in production
SCHEDULER_ENABLED=true

# Environment
ENVIRONMENT=production
```

## Important Notes About Database URLs

**CRITICAL:** The project uses **async** database drivers:
- Local: `sqlite+aiosqlite://`
- Production: `postgresql+asyncpg://`

**For Alembic migrations**, the async driver is automatically stripped in `alembic/env.py`:
- `+aiosqlite` → removed (becomes `sqlite://`)
- `+asyncpg` → removed (becomes `postgresql://`)

**This is already configured** - do NOT modify unless you understand the async/sync driver differences.

## Installing Dependencies

### First Time Setup

```bash
cd "/Users/yasirmohammad/Side Projects/ai-model-tracker/backend"
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Adding New Dependencies

```bash
source venv/bin/activate
pip install <package-name>
pip freeze > requirements.txt  # Update requirements
```

**Important packages already installed:**
- `fastapi` - Web framework
- `uvicorn` - ASGI server
- `sqlalchemy` - ORM
- `alembic` - Migrations
- `asyncpg` - PostgreSQL async driver
- `aiosqlite` - SQLite async driver
- `greenlet` - Required for async SQLAlchemy
- `apscheduler` - Background jobs
- `httpx` - Async HTTP client (for Apify)
- `pydantic-settings` - Environment config

## Common Development Tasks

### Adding a New API Endpoint

1. Create router in `app/routers/`
2. Define Pydantic schemas in `app/schemas/`
3. Add business logic in `app/services/`
4. Register router in `app/main.py`

Example:
```python
# In app/routers/models.py
from fastapi import APIRouter
router = APIRouter()

@router.get("/models")
async def get_models():
    return {"models": [...]}

# In app/main.py
from app.routers import models
app.include_router(models.router, prefix="/api", tags=["models"])
```

### Adding a Background Job

1. Define job function in `app/scheduler/jobs.py`
2. Register in scheduler (in `app/main.py` lifespan)

Example:
```python
# In app/scheduler/jobs.py
async def daily_scrape_job():
    # Scraping logic here
    pass

# In app/main.py lifespan
if settings.scheduler_enabled:
    scheduler.add_job(
        daily_scrape_job,
        'cron',
        hour=2,  # Run at 2 AM UTC
        id='daily_scrape'
    )
    scheduler.start()
```

### Modifying Database Models

1. Edit model in `app/models/`
2. Create migration: `alembic revision --autogenerate -m "Description"`
3. Review generated migration in `alembic/versions/`
4. Run migration: `alembic upgrade head`

**IMPORTANT:** Always review auto-generated migrations before running them!

## Project Conventions

### Code Style
- Use **async/await** for all database operations
- Use **type hints** for function parameters and returns
- Follow **FastAPI** patterns for dependency injection
- Keep business logic in `services/`, not in routers

### Database Conventions
- All timestamps use **UTC** (`datetime.utcnow()`)
- Primary keys are auto-incrementing integers (except Tweets which use Twitter ID)
- Foreign keys use `model_id` naming convention
- Indexes on frequently queried fields (timestamps, foreign keys)

### API Response Format
- Use Pydantic schemas for all responses
- Return structured JSON (not plain strings)
- Include timestamps in ISO format
- Use proper HTTP status codes

### Error Handling
- Catch exceptions in route handlers
- Return meaningful error messages
- Log errors for debugging
- Use FastAPI's `HTTPException` for API errors

## Troubleshooting

### "No module named 'app'"

**Solution:** Make sure you're running from the `backend/` directory:
```bash
cd "/Users/yasirmohammad/Side Projects/ai-model-tracker/backend"
```

### "No module named 'greenlet'"

**Solution:** Install greenlet:
```bash
source venv/bin/activate
pip install greenlet
```

### Migration Fails with "Table already exists"

**Solution:** Either:
1. Drop all tables and start fresh (development only!)
2. Use `alembic stamp head` to mark current state
3. Create a new migration with specific changes

### Server Won't Start - Port Already in Use

**Solution:** Kill existing process:
```bash
lsof -ti:8000 | xargs kill -9
```

### Database Connection Errors

**Check:**
1. `.env` file exists in `backend/` directory
2. `DATABASE_URL` is correctly formatted
3. For PostgreSQL: server is running and accessible
4. For SQLite: file permissions are correct

## Testing

### Manual API Testing

```bash
# Health check
curl http://127.0.0.1:8000/health

# List models (when implemented)
curl http://127.0.0.1:8000/models

# Get popularity data (when implemented)
curl "http://127.0.0.1:8000/popularity?start_date=2026-01-01&end_date=2026-02-09"
```

### Database Testing

```bash
# Check seeded models
cd "/Users/yasirmohammad/Side Projects/ai-model-tracker/backend"
sqlite3 ai_tracker.db "SELECT name, color FROM models;"
```

## Deployment Notes

### Render.com Deployment

1. Backend deploys from `backend/` directory
2. `render.yaml` defines services
3. Environment variables set in Render dashboard
4. Migrations run automatically via `start.sh`
5. TimescaleDB extension must be enabled manually:
   ```sql
   CREATE EXTENSION IF NOT EXISTS timescaledb;
   ```

### Production Checklist

- [ ] Set `ENVIRONMENT=production` in `.env`
- [ ] Set real `APIFY_API_KEY`
- [ ] Set `SCHEDULER_ENABLED=true`
- [ ] Use PostgreSQL `DATABASE_URL` (not SQLite)
- [ ] Enable TimescaleDB extension
- [ ] Run migrations: `alembic upgrade head`
- [ ] Seed models: `python scripts/seed_models.py`
- [ ] Test health endpoint
- [ ] Verify scheduler is running

## Future Phases (Not Yet Implemented)

### Phase 2: Apify Integration
- `app/integrations/apify.py` - Twitter scraper client
- `app/services/scraper.py` - Scraping orchestration
- `app/routers/admin.py` - Manual trigger endpoint

### Phase 3: Sentiment Analysis
- `app/services/sentiment.py` - Keyword scoring algorithm
- `app/services/aggregator.py` - Daily rollups

### Phase 4: Background Scheduler
- Daily scraping job at 2 AM UTC
- Error handling and retry logic

### Phase 5: API Endpoints
- `GET /models` - List tracked models
- `GET /popularity` - Time-series data
- `GET /latest` - Current rankings

### Phase 6: Frontend
- `frontend/index.html` - Main page
- `frontend/scripts/chart.js` - Chart.js visualization
- `frontend/scripts/api.js` - API client

### Phase 7: Deployment
- Full production deployment to Render
- PostgreSQL + TimescaleDB setup

### Phase 8: Backfill & Polish
- Historical data backfill (90 days)
- Performance optimization
- Documentation

## Key Files to Understand

| File | Purpose | When to Edit |
|------|---------|--------------|
| `app/main.py` | FastAPI app, routers, scheduler | Adding routers, middleware, startup logic |
| `app/config.py` | Environment settings | Adding new env variables |
| `app/database.py` | Database connection | Changing DB engine settings |
| `app/models/*.py` | Database schema | Modifying tables/columns |
| `app/schemas/*.py` | API request/response | Adding new endpoints |
| `alembic/env.py` | Migration config | Rarely (already configured) |
| `.env` | Environment variables | Setting API keys, DB URLs |
| `requirements.txt` | Python dependencies | Adding new packages |

## Commands Reference

### Development
```bash
# Activate venv
source venv/bin/activate

# Run server
uvicorn app.main:app --reload

# Run migrations
alembic upgrade head

# Seed models
python scripts/seed_models.py
```

### Database
```bash
# Create migration
alembic revision --autogenerate -m "message"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1

# Check SQLite
sqlite3 ai_tracker.db
```

### Utilities
```bash
# Install dependencies
pip install -r requirements.txt

# Update dependencies
pip freeze > requirements.txt

# Check running processes
lsof -ti:8000
```

## Permission Notes for Claude Code

- ✅ **Full permission** to run bash commands with `dangerouslyDisableSandbox: true`
- ✅ **Full permission** to modify code files
- ✅ **Full permission** to create/modify database migrations
- ✅ **Full permission** to install Python packages
- ⚠️ **Be careful** with production database operations
- ⚠️ **Always test** migrations on local SQLite first

## Contact & Support

This project is managed by the user. For questions about:
- **Architecture decisions**: Refer to `/Users/yasirmohammad/.claude/plans/crystalline-booping-cocke.md`
- **Original design**: See implementation plan in the Claude plans directory
- **API design**: Check the plan document for endpoint specifications

---

**Last Updated:** 2026-02-09
**Claude Code Version:** This file is for Claude Code CLI tool
**Project Phase:** Phase 1 Complete (Foundation)
