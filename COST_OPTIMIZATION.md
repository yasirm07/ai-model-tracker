# Cost Optimization Guide

## 📊 Cost Comparison

### Original Configuration
- **Models**: 6 (GPT, Claude, Gemini, Llama, DeepSeek, Grok)
- **Tweets per model**: 200/day
- **Frequency**: Daily
- **Monthly tweets**: 6 × 200 × 30 = **36,000 tweets**
- **Cost**: $14.40/month (tweets) + $49/month (Apify Starter) = **~$63/month**

### Optimized Configuration (Current)
- **Models**: 3 (GPT, Claude, Gemini) ✅
- **Tweets per model**: 50/day (75% reduction)
- **Smart sampling**: Enabled (filters low-engagement tweets)
- **Priority models**: GPT & Claude get 50% more tweets
- **Monthly tweets**: ~4,500 tweets (87% reduction!)
- **Cost**: $1.80/month (tweets) + $49/month (Apify) = **~$50/month**

**Savings: $13/month or 20% reduction**

---

## 🎯 Smart Sampling Features

### 1. Reduced Tweet Volume
```env
SCRAPE_TWEETS_PER_MODEL=50  # Down from 200
```

### 2. Engagement-Based Filtering
```env
ENABLE_SMART_SAMPLING=true
MIN_ENGAGEMENT_THRESHOLD=10  # Skip tweets with < 10 total interactions
```

This filters out noise and focuses on tweets that actually matter.

### 3. Priority Models
```env
PRIORITY_MODELS=GPT,Claude
PRIORITY_MODEL_MULTIPLIER=1.5
```

- GPT gets 75 tweets/day (50 × 1.5)
- Claude gets 75 tweets/day (50 × 1.5)
- Gemini gets 50 tweets/day (standard)

### 4. Fewer Models
Tracking only the top 3 most important AI models reduces costs by 50%.

---

## 💰 Further Cost Reduction Options

### Option A: Scrape Every 2 Days (50% savings)
```env
SCRAPE_FREQUENCY_HOURS=48  # Every 2 days instead of daily
```
Monthly cost: **~$25/month**

### Option B: Free Tier Only (max ~12,500 tweets/month)
- Set `SCRAPE_TWEETS_PER_MODEL=25`
- Disable priority model multiplier
- Monthly cost: **$5/month** (free tier credit)

### Option C: Weekend-Only Scraping (70% savings)
- Scrape only on weekends (2 days/week)
- Monthly cost: **~$15/month**

---

## 🔧 Configuration Quick Reference

Edit `/Users/yasirmohammad/Side Projects/ai-model-tracker/backend/.env`:

```env
# === COST CONTROL ===
SCRAPE_TWEETS_PER_MODEL=50
SCRAPE_DAYS_BACK=1
SCRAPE_FREQUENCY_HOURS=24

# === SMART SAMPLING ===
ENABLE_SMART_SAMPLING=true
MIN_ENGAGEMENT_THRESHOLD=10

# === PRIORITY MODELS ===
PRIORITY_MODELS=GPT,Claude
PRIORITY_MODEL_MULTIPLIER=1.5
```

---

## 📈 Quality vs Cost Trade-offs

| Configuration | Monthly Cost | Tweets/Month | Data Quality |
|--------------|--------------|--------------|--------------|
| Original (6 models, 200/day) | $63 | 36,000 | Excellent |
| **Optimized (3 models, 50/day)** | **$50** | **4,500** | **Very Good** ✅ |
| Every 2 days | $25 | 2,250 | Good |
| Free tier only | $5 | ~1,500 | Acceptable |
| Weekend only | $15 | ~900 | Fair |

**Recommendation**: Stick with the Optimized configuration. It maintains high data quality while reducing costs by 20%.

---

## 🚀 How It Works

### Before Smart Sampling:
```
Scrape 200 tweets → Store all 200 → 200 tweets in DB
```

### After Smart Sampling:
```
Scrape 50 tweets → Filter low-engagement → ~35-40 quality tweets in DB
```

The remaining 35-40 high-engagement tweets provide better signal than 200 random tweets!

---

## 🎓 Understanding the Math

### Engagement Threshold Example:
```python
tweet = {
    "likes": 5,
    "retweets": 2,
    "replies": 1
}
total_engagement = 5 + 2 + 1 = 8

# If MIN_ENGAGEMENT_THRESHOLD = 10
# This tweet is FILTERED OUT (8 < 10)
```

Only tweets with 10+ total interactions are stored. This:
- Reduces noise from bot/spam tweets
- Focuses on content people actually care about
- Improves sentiment score accuracy
- **Saves money by storing fewer tweets**

---

## 📊 Expected Monthly Breakdown

### Optimized Setup (3 models, smart sampling):
```
GPT:     75 tweets/day × 30 days = 2,250 tweets
Claude:  75 tweets/day × 30 days = 2,250 tweets
Gemini:  50 tweets/day × 30 days = 1,500 tweets
─────────────────────────────────────────────
After engagement filtering (~80% pass):
Total: ~4,800 tweets/month

Cost: $0.40 per 1,000 tweets
4,800 ÷ 1,000 × $0.40 = $1.92/month
Plus Apify Starter: $49/month
─────────────────────────────────────────────
TOTAL: ~$51/month
```

---

## 🛠️ Testing Your Configuration

Test the scraper with your new settings:

```bash
curl -X POST "http://localhost:8000/admin/trigger-scrape?max_tweets=50&days_back=1"
```

Check logs for smart sampling output:
```
[PRIORITY] GPT gets 75 tweets (priority model)
[SAMPLING] Filtered 12 low-engagement tweets (< 10 engagement)
```

---

## ✅ Enabled Models

Currently tracking:
- ✅ GPT (priority)
- ✅ Claude (priority)
- ✅ Gemini (standard)
- ❌ Llama (disabled)
- ❌ DeepSeek (disabled)
- ❌ Grok (disabled)

To change models, see: `/backend/scripts/manage_models.py`
