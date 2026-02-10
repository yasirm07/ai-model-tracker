"""
Add sample data for testing the frontend.
This creates realistic-looking tweets and sentiment scores.
"""
import asyncio
import sys
from pathlib import Path
from datetime import datetime, timedelta
import random

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.database import AsyncSessionLocal
from app.models.tweet import Tweet
from app.models.sentiment import SentimentScore
from app.models.model import Model
from sqlalchemy import select


async def create_sample_data():
    """Create sample tweets and sentiment scores."""

    async with AsyncSessionLocal() as db:
        # Get all models
        result = await db.execute(select(Model))
        models = result.scalars().all()

        if not models:
            print("No models found! Run: python scripts/seed_models.py")
            return

        print(f"Creating sample data for {len(models)} models...")

        # Generate data for the past 30 days
        days = 30
        tweets_per_day = 10

        total_tweets = 0
        total_scores = 0

        for model in models:
            print(f"  Creating data for {model.name}...")

            for day_offset in range(days):
                date = datetime.utcnow() - timedelta(days=day_offset)

                # Generate random tweets for this day
                for i in range(tweets_per_day):
                    tweet_id = int(datetime.utcnow().timestamp() * 1000) + random.randint(1000, 9999)

                    # Check if tweet exists
                    existing = await db.execute(
                        select(Tweet).where(Tweet.id == tweet_id)
                    )
                    if existing.scalar_one_or_none():
                        continue

                    # Random engagement metrics
                    likes = random.randint(5, 5000)
                    retweets = random.randint(1, 1000)
                    replies = random.randint(0, 500)

                    # Create tweet
                    tweet = Tweet(
                        id=tweet_id,
                        model_id=model.id,
                        text=f"Sample tweet about {model.name} #{i}",
                        author=f"user{random.randint(1, 100)}",
                        created_at=date - timedelta(hours=random.randint(0, 23)),
                        likes=likes,
                        retweets=retweets,
                        replies=replies,
                        url=f"https://twitter.com/user/status/{tweet_id}",
                    )
                    db.add(tweet)
                    total_tweets += 1

                    # Create sentiment score
                    # Vary scores to create interesting trends
                    base_score = 50 + random.gauss(0, 15)  # Normal distribution around 50

                    # Add some model-specific biases for variety
                    if model.name == "GPT":
                        base_score += 10  # GPT slightly more popular
                    elif model.name == "Claude":
                        base_score += 5
                    elif model.name == "DeepSeek":
                        base_score -= 5  # DeepSeek less popular

                    # Clamp to 0-100
                    final_score = max(0, min(100, base_score))

                    sentiment = SentimentScore(
                        tweet_id=tweet.id,
                        model_id=model.id,
                        timestamp=tweet.created_at,
                        keyword_sentiment=random.uniform(-0.5, 0.5),
                        engagement_score=random.uniform(20, 80),
                        final_score=final_score,
                    )
                    db.add(sentiment)
                    total_scores += 1

        await db.commit()

        print(f"\n✓ Created {total_tweets} sample tweets")
        print(f"✓ Created {total_scores} sentiment scores")
        print(f"✓ Data spans {days} days")
        print("\nYou can now test the frontend!")


if __name__ == "__main__":
    asyncio.run(create_sample_data())
