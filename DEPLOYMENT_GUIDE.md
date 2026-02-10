# Deployment Guide - AI Model Popularity Tracker

This guide walks you through deploying the AI Model Popularity Tracker to Render.com.

## Prerequisites

Before you begin, ensure you have:
- [x] GitHub account
- [x] Render.com account (free tier works)
- [x] Apify account with API key ([Get it here](https://console.apify.com/account/integrations))
- [x] Your code pushed to a GitHub repository

## Step 1: Prepare Your Repository

1. **Ensure all code is committed**:
   ```bash
   cd ai-model-tracker
   git status
   git add .
   git commit -m "Ready for deployment"
   ```

2. **Push to GitHub**:
   ```bash
   git remote add origin https://github.com/YOUR_USERNAME/ai-model-tracker.git
   git push -u origin main
   ```

## Step 2: Deploy Using Render Blueprint

1. **Go to Render Dashboard**:
   - Navigate to https://dashboard.render.com/
   - Log in or create an account

2. **Create New Blueprint**:
   - Click "New +" button (top right)
   - Select "Blueprint"

3. **Connect Repository**:
   - Connect your GitHub account if not already connected
   - Select the `ai-model-tracker` repository
   - Click "Connect"

4. **Review Blueprint**:
   - Render will detect `render.yaml`
   - You should see 3 services listed:
     - `ai-tracker-db` (PostgreSQL)
     - `ai-tracker-backend` (Web Service)
     - `ai-tracker-frontend` (Static Site)
   - Click "Apply"

5. **Wait for Initial Deployment**:
   - This may take 5-10 minutes
   - The database will be created first
   - Then backend will build and deploy
   - Finally, frontend will deploy

## Step 3: Configure Environment Variables

1. **Set Apify API Key**:
   - Go to the `ai-tracker-backend` service in Render dashboard
   - Click "Environment" in the left sidebar
   - Find `APIFY_API_KEY` variable
   - Click "Edit" and paste your Apify API key
   - Click "Save Changes"
   - The service will automatically redeploy

2. **Verify Other Variables**:
   All other environment variables should be auto-configured:
   - `DATABASE_URL` - Auto-linked from database service
   - `SCHEDULER_ENABLED` - Set to `true`
   - `ENVIRONMENT` - Set to `production`
   - `CORS_ORIGINS` - Set to frontend URL

## Step 4: Initialize Database

The database migrations run automatically on startup, but you need to seed the models.

1. **Access Backend Shell**:
   - In Render dashboard, go to `ai-tracker-backend` service
   - Click "Shell" tab at the top
   - A terminal will open in your service container

2. **Seed AI Models**:
   ```bash
   cd backend
   python scripts/seed_models.py
   ```

   You should see:
   ```
   Seeding AI models...
   ✓ Created model: GPT
   ✓ Created model: Claude
   ✓ Created model: Gemini
   ✓ Created model: Llama
   ✓ Created model: DeepSeek
   ✓ Created model: Grok
   Successfully seeded 6 models!
   ```

## Step 5: Backfill Initial Data (Optional but Recommended)

To populate the dashboard with historical data:

```bash
cd backend
python scripts/backfill_historical_data.py --days 7 --tweets-per-day 30
```

This will:
- Fetch tweets from the past 7 days
- Process approximately 30 tweets per day per model
- Calculate sentiment scores
- Take 5-10 minutes depending on API response times

**Note**: Apify charges based on usage, so start with fewer days initially.

## Step 6: Update Frontend API URL

1. **Get Backend URL**:
   - In Render dashboard, go to `ai-tracker-backend`
   - Copy the service URL (e.g., `https://ai-tracker-backend.onrender.com`)

2. **Update Frontend Configuration**:
   - Open `frontend/app.js` in your repository
   - Find the line: `const API_BASE_URL = 'http://127.0.0.1:8000';`
   - Replace with your backend URL: `const API_BASE_URL = 'https://ai-tracker-backend.onrender.com';`
   - Commit and push:
     ```bash
     git add frontend/app.js
     git commit -m "Update API URL for production"
     git push
     ```

3. **Wait for Automatic Redeployment**:
   - Render auto-deploys on git push
   - Frontend will update in ~1 minute

## Step 7: Verify Deployment

1. **Check Health Endpoint**:
   ```bash
   curl https://ai-tracker-backend.onrender.com/health
   ```

   Should return:
   ```json
   {
     "status": "ok",
     "app": "AI Model Popularity Tracker",
     "timestamp": "2026-02-09T...",
     "environment": "production"
   }
   ```

2. **Check Models Endpoint**:
   ```bash
   curl https://ai-tracker-backend.onrender.com/models
   ```

   Should return array of 6 models.

3. **Open Frontend**:
   - Go to `https://ai-tracker-frontend.onrender.com`
   - You should see the dashboard
   - If you backfilled data, the chart should show trends

4. **Check API Documentation**:
   - Visit `https://ai-tracker-backend.onrender.com/docs`
   - Interactive Swagger UI should load

## Step 8: Test Manual Scraping

Trigger a manual scrape to verify everything works:

```bash
curl -X POST "https://ai-tracker-backend.onrender.com/admin/trigger-scrape?max_tweets=20&days_back=1"
```

Check the response for success status and new tweets count.

## Step 9: Verify Scheduler

The scheduler runs daily at 2 AM UTC. To verify it's configured:

1. **Check Backend Logs**:
   - Go to `ai-tracker-backend` in Render dashboard
   - Click "Logs" tab
   - Look for: `Scheduler started` message
   - You should see: `Scheduled jobs: - Daily scrape: 02:00 UTC`

2. **Wait for First Scheduled Run** (or trigger manually):
   - The first automated run will happen at 2 AM UTC
   - Check logs the next day for: `[timestamp] Starting daily scrape job...`

## Cost Monitoring

Monitor your costs in respective dashboards:

- **Render**: https://dashboard.render.com/billing
  - PostgreSQL: $7/month (Starter)
  - Backend: $7/month (Starter)
  - Frontend: Free
  - Total: $14/month

- **Apify**: https://console.apify.com/billing
  - Typically ~$4/month for daily scraping
  - Varies based on tweet volume

## Troubleshooting

### Database Connection Issues
- Verify `DATABASE_URL` is set in backend environment
- Check database service is running (green status)
- Review backend logs for connection errors

### Migrations Not Running
- Check backend logs during startup
- Manually run: `alembic upgrade head` in backend shell
- Verify alembic is installed: `pip list | grep alembic`

### Scheduler Not Working
- Verify `SCHEDULER_ENABLED=true` in environment
- Check for error logs related to APScheduler
- Ensure timezone is UTC for cron triggers

### Frontend Can't Reach Backend
- Verify API URL in `frontend/app.js`
- Check CORS settings in backend (should include frontend URL)
- Open browser DevTools → Network tab to see API errors

### Apify Errors
- Verify API key is correct
- Check Apify dashboard for rate limits
- Ensure you have credits available
- Try reducing `max_tweets` parameter

## Maintenance

### Updating the Application

1. Make changes locally and test
2. Commit and push to GitHub
3. Render auto-deploys on push
4. Check logs to verify successful deployment

### Database Backups

Render automatically backs up PostgreSQL databases:
- Daily backups on Starter plan and above
- Restore from dashboard if needed

### Monitoring

Set up monitoring in Render:
- Enable email notifications for failed deployments
- Set up uptime monitoring (external service like UptimeRobot)
- Monitor Apify usage to avoid unexpected costs

## Next Steps

After successful deployment:

1. **Customize Models**: Add or remove AI models in `scripts/seed_models.py`
2. **Adjust Scraping Frequency**: Modify cron schedule in `app/scheduler/scheduler.py`
3. **Tune Sentiment Algorithm**: Adjust keywords and weights in `app/services/sentiment_service.py`
4. **Add Analytics**: Integrate Google Analytics or similar
5. **Set Up Alerts**: Configure notifications for significant trends

## Support

For issues specific to:
- **Render**: https://render.com/docs
- **Apify**: https://docs.apify.com
- **TimescaleDB**: https://docs.timescale.com

Good luck with your deployment! 🚀
