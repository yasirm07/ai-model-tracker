# Quick Start Guide

Get the AI Model Popularity Tracker running locally in 5 minutes!

## Prerequisites

- Python 3.9 or higher
- pip and venv
- A terminal/command prompt

## Installation (5 steps)

### 1. Set up Python environment

```bash
cd ai-model-tracker/backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment variables

```bash
# Create .env file
cat > .env << 'EOF'
DATABASE_URL=sqlite+aiosqlite:///./ai_tracker.db
APIFY_API_KEY=your_api_key_here
SCHEDULER_ENABLED=false
ENVIRONMENT=development
EOF
```

**Note**: For testing, you can use a placeholder for `APIFY_API_KEY`. It's only needed when you actually trigger scraping.

### 3. Initialize database

```bash
# Run migrations
alembic upgrade head

# Seed AI models
python scripts/seed_models.py
```

You should see:
```
Successfully seeded 6 models!
```

### 4. Verify setup (optional)

```bash
python scripts/verify_setup.py
```

This checks that everything is configured correctly.

### 5. Start the backend

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete.
```

## Testing the API

Open a new terminal and test the health endpoint:

```bash
curl http://127.0.0.1:8000/health
```

Expected response:
```json
{
  "status": "ok",
  "app": "AI Model Popularity Tracker",
  "timestamp": "2026-02-09T...",
  "environment": "development"
}
```

Get the list of models:
```bash
curl http://127.0.0.1:8000/models
```

## Opening the Frontend

1. Open a web browser
2. Navigate to: `frontend/index.html`
   - Or use: `open frontend/index.html` (macOS)
   - Or use: `start frontend/index.html` (Windows)

The dashboard will load, but won't show data yet since we haven't scraped any tweets.

## Getting Data (Optional - Requires Apify API Key)

If you have an Apify API key, you can scrape some data:

### Option 1: Manual Trigger (Recommended for testing)

```bash
curl -X POST "http://127.0.0.1:8000/admin/trigger-scrape?max_tweets=10&days_back=1"
```

This will scrape 10 tweets from the past day for each model.

### Option 2: Backfill Historical Data

```bash
cd backend
python scripts/backfill_historical_data.py --days 7 --tweets-per-day 10
```

This provides more data for a better-looking chart.

## Viewing the Results

After scraping data:
1. Refresh the frontend in your browser
2. You should see the popularity chart populated
3. The "Current Rankings" section will show model scores

## API Documentation

Interactive API docs are available at:
- http://127.0.0.1:8000/docs (Swagger UI)
- http://127.0.0.1:8000/redoc (ReDoc)

## Next Steps

- **Customize Models**: Edit `scripts/seed_models.py` to add your own models
- **Adjust Scraping**: Modify search queries in the database
- **Enable Scheduler**: Set `SCHEDULER_ENABLED=true` for daily auto-scraping
- **Deploy**: Follow [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) to deploy to production

## Troubleshooting

### "Module not found" errors
Make sure you activated the virtual environment:
```bash
source venv/bin/activate
```

### Database errors
Delete the database and recreate:
```bash
rm ai_tracker.db
alembic upgrade head
python scripts/seed_models.py
```

### Port already in use
Change the port number:
```bash
uvicorn app.main:app --reload --port 8001
```

### Frontend can't reach backend
- Make sure backend is running on port 8000
- Check that `API_BASE_URL` in `frontend/app.js` is set to `http://127.0.0.1:8000`

## Getting an Apify API Key

1. Sign up at https://apify.com (free tier available)
2. Go to https://console.apify.com/account/integrations
3. Copy your API key
4. Paste it in your `.env` file

The free tier includes:
- $5 of free credits each month
- Enough for testing and small-scale scraping

## Support

For detailed documentation, see:
- [README.md](README.md) - Full project overview
- [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) - Production deployment

Happy tracking! 📊
