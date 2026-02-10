"""Service for storing and processing tweets."""
from datetime import datetime
from typing import Dict, List

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.tweet import Tweet
from app.models.sentiment import SentimentScore


class TweetService:
    """Service for handling tweet storage and processing."""

    def __init__(self, db: AsyncSession):
        """Initialize tweet service."""
        self.db = db

    async def store_tweets(
        self,
        model_id: int,
        tweets: List[Dict],
    ) -> tuple[int, int]:
        """
        Store tweets in the database with smart engagement filtering.

        Args:
            model_id: ID of the AI model these tweets are about
            tweets: List of normalized tweet dictionaries

        Returns:
            Tuple of (new_count, duplicate_count)
        """
        from app.config import settings

        new_count = 0
        duplicate_count = 0
        filtered_count = 0

        for tweet_data in tweets:
            try:
                # Smart sampling: Skip low-engagement tweets if enabled
                if settings.enable_smart_sampling:
                    total_engagement = (
                        tweet_data.get("likes", 0) +
                        tweet_data.get("retweets", 0) +
                        tweet_data.get("replies", 0)
                    )
                    if total_engagement < settings.min_engagement_threshold:
                        filtered_count += 1
                        continue

                # Check if tweet already exists
                existing = await self.db.execute(
                    select(Tweet).where(Tweet.id == tweet_data["id"])
                )
                if existing.scalar_one_or_none():
                    duplicate_count += 1
                    continue

                # Create new tweet
                tweet = Tweet(
                    id=tweet_data["id"],
                    model_id=model_id,
                    text=tweet_data["text"],
                    author=tweet_data["author"],
                    created_at=tweet_data["created_at"],
                    likes=tweet_data["likes"],
                    retweets=tweet_data["retweets"],
                    replies=tweet_data["replies"],
                    url=tweet_data["url"],
                    scraped_at=datetime.utcnow(),
                )

                self.db.add(tweet)
                new_count += 1

            except Exception as e:
                print(f"Error storing tweet {tweet_data.get('id')}: {e}")
                continue

        await self.db.commit()

        if filtered_count > 0:
            print(f"  [SAMPLING] Filtered {filtered_count} low-engagement tweets (< {settings.min_engagement_threshold} engagement)")

        return new_count, duplicate_count

    async def get_recent_tweets(
        self,
        model_id: int,
        limit: int = 100,
    ) -> List[Tweet]:
        """Get recent tweets for a model."""
        result = await self.db.execute(
            select(Tweet)
            .where(Tweet.model_id == model_id)
            .order_by(Tweet.created_at.desc())
            .limit(limit)
        )
        return result.scalars().all()

    async def get_tweet_count(self, model_id: int) -> int:
        """Get total tweet count for a model."""
        result = await self.db.execute(
            select(Tweet).where(Tweet.model_id == model_id)
        )
        return len(result.scalars().all())
