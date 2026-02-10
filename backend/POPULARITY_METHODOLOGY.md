# Popularity Score Methodology

## The Problem with Pure Sampling

If we sample 50 tweets from each model, we lose the **volume signal**:

```
Reality:
- GPT:     100,000 tweets/day (high buzz)
- Claude:    10,000 tweets/day (moderate buzz)
- Gemini:     2,000 tweets/day (low buzz)

With equal sampling (50 tweets each):
- We only compare sentiment/engagement of 50 tweets
- We LOSE the 50x volume difference!
```

**This is a critical flaw** - volume matters for popularity!

---

## Improved Methodology

### Three Components of Popularity:

1. **Volume** (40%) - How much are people talking about it?
2. **Engagement** (40%) - How much do people care about what's being said?
3. **Sentiment** (20%) - Are they saying positive or negative things?

### Formula:

```python
popularity_score = (
    0.40 * volume_score +      # Tweet volume relative to others
    0.40 * engagement_score +  # Avg likes/RTs/replies (log scale)
    0.20 * sentiment_score     # Keyword-based sentiment
)
```

---

## Component Breakdowns

### 1. Volume Score (0-100)

**Tracks:** How many tweets mention this model compared to others

**Calculation:**
```python
# Get tweet volume for each model on a given day
volumes = {
    "GPT": 50000,
    "Claude": 10000,
    "Gemini": 5000
}

# Normalize to 0-100 scale using log scale
max_volume = max(volumes.values())  # 50000
volume_score = (log10(model_volume + 1) / log10(max_volume + 1)) * 100
```

**Why log scale?**
- Going from 100 to 1,000 tweets is a bigger jump than 10,000 to 10,900
- Log scale captures relative growth better

**Example:**
```python
GPT:     (log10(50001) / log10(50001)) * 100 = 100.0
Claude:  (log10(10001) / log10(50001)) * 100 = 85.5
Gemini:  (log10(5001) / log10(50001)) * 100 = 78.8
```

### 2. Engagement Score (0-100)

**Tracks:** Average engagement (likes + RTs + replies) on tweets

**Current implementation:**
```python
weighted_engagement = (retweets * 3.0) + (likes * 1.0) + (replies * 2.0)
engagement_score = (log10(weighted_engagement + 1) / log10(1_000_000)) * 100
```

**This stays the same** - already well-designed!

### 3. Sentiment Score (0-100)

**Tracks:** Positive vs negative keyword sentiment

**Current implementation:**
```python
keyword_sentiment = calculate_keyword_sentiment(text)  # -1.0 to +1.0
sentiment_score = (keyword_sentiment + 1) * 50  # Convert to 0-100
```

**This also stays the same.**

---

## Implementation Strategy

### Option A: Track Volume Metadata (Recommended)

**Store volume data without scraping more tweets:**

```python
# When scraping, capture the total available before sampling
scrape_result = {
    "total_tweets_found": 50000,      # How many tweets existed
    "tweets_sampled": 50,              # How many we actually scraped
    "tweets_stored": 35                # After filtering low-engagement
}
```

**Pros:**
- No additional API costs
- Captures true popularity signal
- Lightweight (just metadata)

**Cons:**
- Apify might not return total count (need to verify)
- If not available, we need to estimate

### Option B: Progressive Sampling

**Sample proportionally to volume:**

```python
# First, do a lightweight "count only" query for each model
volumes = {
    "GPT": 50000,
    "Claude": 10000,
    "Gemini": 5000
}

# Then sample proportionally (keeping total = 150 tweets)
samples = {
    "GPT": 115,      # (50000/65000) * 150
    "Claude": 23,    # (10000/65000) * 150
    "Gemini": 12     # (5000/65000) * 150
}
```

**Pros:**
- Sample size reflects actual buzz
- No need to track metadata

**Cons:**
- More complex sampling logic
- Still costs the same (150 total tweets)
- Smaller models get very few samples (less reliable sentiment)

### Option C: Hybrid Approach (Best)

**Combine equal sampling + volume tracking:**

1. Sample 50 tweets from each (equal, reliable sentiment)
2. Track total volume as metadata
3. Combine both in final score

**Final Score Formula:**
```python
# Per-model calculation
sentiment_quality = (0.6 * engagement_score) + (0.4 * sentiment_score)

# Normalize volume across models
volume_score = (log10(total_tweets + 1) / log10(max_tweets + 1)) * 100

# Weighted combination
final_popularity = (0.40 * volume_score) + (0.60 * sentiment_quality)
```

**Pros:**
- Captures both buzz (volume) and quality (sentiment/engagement)
- Equal sampling ensures reliable sentiment for all models
- Volume metadata is cheap to collect

---

## Example Comparison

### Scenario:
```
Model    | Volume | Avg Engagement | Avg Sentiment
---------|--------|----------------|---------------
GPT      | 50,000 | High (80/100)  | Positive (70/100)
Claude   | 10,000 | Very High (90) | Very Pos (85)
Gemini   | 5,000  | Medium (60)    | Neutral (50)
```

### Old Method (sentiment + engagement only):
```
GPT:     (0.6 * 80) + (0.4 * 70) = 76.0
Claude:  (0.6 * 90) + (0.4 * 85) = 88.0  ← Claude wins!
Gemini:  (0.6 * 60) + (0.4 * 50) = 56.0
```

### New Method (volume + engagement + sentiment):
```
# Volume scores (normalized)
GPT:     100.0
Claude:  85.5
Gemini:  78.8

# Quality scores (engagement + sentiment)
GPT:     76.0
Claude:  88.0
Gemini:  56.0

# Final (40% volume + 60% quality)
GPT:     (0.4 * 100) + (0.6 * 76) = 85.6  ← GPT wins!
Claude:  (0.4 * 85.5) + (0.6 * 88) = 87.0
Gemini:  (0.4 * 78.8) + (0.6 * 56) = 65.1
```

**Interpretation:**
- **Claude** has higher quality discussions (better sentiment/engagement)
- **GPT** has much higher buzz/volume (5x more tweets)
- With volume weighted at 40%, GPT narrowly wins (more popular overall)

---

## Recommendation

**Use Option C (Hybrid Approach):**

1. Keep equal sampling (50-75 tweets per model)
2. Add volume tracking metadata
3. Adjust final score to include volume

This gives you:
- ✅ Reliable sentiment (enough samples from each)
- ✅ True popularity signal (volume matters!)
- ✅ No additional API costs
- ✅ Balanced view of buzz vs quality

---

## Next Steps

1. Add `DailyVolumeStats` table (track total_tweets_found)
2. Update scraper to capture volume metadata
3. Update popularity calculation to include volume
4. Adjust weighting (suggest: 40% volume, 40% engagement, 20% sentiment)
