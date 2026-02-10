# AI Model Popularity Tracker

Track and compare the popularity of different AI models (GPT, Claude, Gemini) based on **real-time Twitter volume**.

## What It Does

This application tracks how many tweets mention each AI model and ranks them purely by volume - the more people are talking about a model, the higher it ranks.

**Volume-Based Scoring:**
- 🔥 **100% based on tweet volume** (not sentiment or engagement)
- 📊 Uses logarithmic scaling for fair comparison
- 📈 Tracks trends over time
- ⚡ Real-time data from Twitter via Apify

## Features

- **Volume Tracking**: Captures actual tweet counts for each model
- **Smart Sampling**: Cost-optimized scraping (50-75 tweets/model/day)
- **Priority Models**: GPT and Claude get 50% more samples
- **API Endpoints**: RESTful API for time-series and latest scores
- **Database**: SQLite (local) or PostgreSQL + TimescaleDB (production)

## Architecture

```
backend/
├── app/
│   ├── integrations/    # Apify Twitter scraper
│   ├── models/          # Database models (volume_stats, tweets, etc.)
│   ├── services/        # Business logic (scraper, popularity calculation)
│   ├── routers/         # API endpoints
│   └── schemas/         # Pydantic models
├── alembic/             # Database migrations
└── .env                 # Configuration (API keys, settings)
```

## Popularity Calculation

**Volume-Only Formula:**
```python
score = (log10(tweet_volume + 1) / log10(10001)) * 100
```

**Example Scores:**
- 10,000 tweets/day → 100 points
- 1,000 tweets/day → 75 points  
- 100 tweets/day → 50 points
- 10 tweets/day → 25 points

## Setup

### Prerequisites
- Python 3.9+
- Apify API key (for Twitter scraping)

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/YOUR_USERNAME/model_popularity_tracker.git
   cd model_popularity_tracker
   ```

2. **Set up the backend:**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env and add your APIFY_API_KEY
   ```

4. **Run database migrations:**
   ```bash
   alembic upgrade head
   ```

5. **Start the server:**
   ```bash
   uvicorn app.main:app --reload
   ```

## API Endpoints

### Get Latest Scores
```bash
GET /api/popularity/latest
```
Returns current popularity scores and rankings.

### Get Time-Series Data
```bash
GET /api/popularity/timeseries?start_date=2024-01-01&end_date=2024-01-31
```
Returns daily popularity scores over time.

### Trigger Manual Scrape (Admin)
```bash
POST /admin/trigger-scrape?max_tweets=50&days_back=1
```

## Cost Optimization

**Current Settings:**
- 3 models tracked (GPT, Claude, Gemini)
- 50 tweets/model/day (75 for priority models)
- Smart sampling with engagement filtering
- **Monthly cost: ~$51** (Apify Starter plan)

See [COST_OPTIMIZATION.md](COST_OPTIMIZATION.md) for details.

## Volume Tracking Methodology

See [POPULARITY_METHODOLOGY.md](POPULARITY_METHODOLOGY.md) for a detailed explanation of why volume matters and how it's calculated.

## Tech Stack

- **Backend**: FastAPI, SQLAlchemy, Pydantic
- **Database**: SQLite (dev), PostgreSQL + TimescaleDB (prod)
- **Scraping**: Apify Twitter Scraper API
- **Migrations**: Alembic

## License

MIT

## Contributing

PRs welcome! Please open an issue first to discuss proposed changes.
