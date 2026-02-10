"""Service for sentiment analysis and scoring."""
import re
from datetime import datetime
from typing import Dict, List

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.tweet import Tweet
from app.models.sentiment import SentimentScore


class SentimentService:
    """Service for calculating sentiment scores from tweets."""

    # Keyword-based sentiment analysis
    POSITIVE_KEYWORDS = [
        "amazing", "awesome", "best", "better", "brilliant", "excellent",
        "fantastic", "great", "impressive", "incredible", "love", "perfect",
        "powerful", "revolutionary", "superior", "wonderful", "game-changer",
        "breakthrough", "outstanding", "phenomenal", "superb", "top-notch",
    ]

    NEGATIVE_KEYWORDS = [
        "bad", "worse", "worst", "terrible", "horrible", "awful", "disappointing",
        "failed", "failure", "broken", "buggy", "slow", "useless", "garbage",
        "trash", "hate", "sucks", "poor", "inferior", "disappointing",
        "frustrating", "annoying", "mediocre", "overhyped",
    ]

    def __init__(self, db: AsyncSession):
        """Initialize sentiment service."""
        self.db = db

    async def calculate_sentiment_for_tweet(
        self,
        tweet: Tweet,
    ) -> SentimentScore:
        """
        Calculate sentiment score for a single tweet.

        Returns:
            SentimentScore object with calculated metrics
        """
        # Calculate keyword sentiment (-1.0 to 1.0)
        keyword_sentiment = self._calculate_keyword_sentiment(tweet.text)

        # Calculate engagement score (0-100)
        engagement_score = self._calculate_engagement_score(
            likes=tweet.likes,
            retweets=tweet.retweets,
            replies=tweet.replies,
        )

        # Calculate final composite score (0-100)
        # Weighted: 60% engagement, 40% sentiment
        sentiment_normalized = (keyword_sentiment + 1) * 50  # Convert -1:1 to 0:100
        final_score = (0.6 * engagement_score) + (0.4 * sentiment_normalized)

        # Create sentiment score record
        sentiment = SentimentScore(
            tweet_id=tweet.id,
            model_id=tweet.model_id,
            timestamp=tweet.created_at,
            keyword_sentiment=keyword_sentiment,
            engagement_score=engagement_score,
            final_score=final_score,
        )

        return sentiment

    async def process_unscored_tweets(self, model_id: int) -> int:
        """
        Process all tweets without sentiment scores for a model.

        Returns:
            Number of tweets processed
        """
        # Get tweets without sentiment scores
        result = await self.db.execute(
            select(Tweet)
            .where(Tweet.model_id == model_id)
            .where(
                ~Tweet.id.in_(
                    select(SentimentScore.tweet_id)
                )
            )
        )
        unscored_tweets = result.scalars().all()

        count = 0
        for tweet in unscored_tweets:
            try:
                sentiment = await self.calculate_sentiment_for_tweet(tweet)
                self.db.add(sentiment)
                count += 1
            except Exception as e:
                print(f"Error calculating sentiment for tweet {tweet.id}: {e}")
                continue

        await self.db.commit()
        return count

    def _calculate_keyword_sentiment(self, text: str) -> float:
        """
        Calculate sentiment based on keyword matching.

        Returns:
            Float between -1.0 (very negative) and 1.0 (very positive)
        """
        text_lower = text.lower()

        # Count positive and negative keywords
        positive_count = sum(
            1 for keyword in self.POSITIVE_KEYWORDS
            if re.search(r'\b' + re.escape(keyword) + r'\b', text_lower)
        )

        negative_count = sum(
            1 for keyword in self.NEGATIVE_KEYWORDS
            if re.search(r'\b' + re.escape(keyword) + r'\b', text_lower)
        )

        # Calculate score
        total = positive_count + negative_count
        if total == 0:
            return 0.0  # Neutral

        sentiment = (positive_count - negative_count) / total
        return max(-1.0, min(1.0, sentiment))

    def _calculate_engagement_score(
        self,
        likes: int,
        retweets: int,
        replies: int,
    ) -> float:
        """
        Calculate engagement score based on Twitter metrics.

        Returns:
            Float between 0-100
        """
        # Weighted engagement: retweets > likes > replies
        # Using logarithmic scale to handle viral tweets
        weighted_engagement = (
            (retweets * 3.0) +
            (likes * 1.0) +
            (replies * 2.0)
        )

        # Log scale normalization (viral tweets can have millions of engagements)
        import math
        if weighted_engagement == 0:
            return 0.0

        # Normalize to 0-100 using log scale
        # Assuming max realistic engagement ~1M weighted points -> score 100
        max_log = math.log10(1_000_000)
        score = (math.log10(weighted_engagement + 1) / max_log) * 100

        return min(100.0, max(0.0, score))

    async def get_daily_aggregates(
        self,
        model_id: int,
        start_date: datetime,
        end_date: datetime,
    ) -> List[Dict]:
        """
        Get daily aggregated sentiment scores for a model.

        Returns:
            List of dictionaries with date, avg_score, and tweet_count
        """
        from sqlalchemy import func, and_

        result = await self.db.execute(
            select(
                func.date(SentimentScore.timestamp).label("date"),
                func.avg(SentimentScore.final_score).label("avg_score"),
                func.count(SentimentScore.id).label("tweet_count"),
            )
            .where(
                and_(
                    SentimentScore.model_id == model_id,
                    SentimentScore.timestamp >= start_date,
                    SentimentScore.timestamp <= end_date,
                )
            )
            .group_by(func.date(SentimentScore.timestamp))
            .order_by(func.date(SentimentScore.timestamp))
        )

        rows = result.all()

        return [
            {
                "date": row.date,
                "score": float(row.avg_score) if row.avg_score else 0.0,
                "tweet_count": row.tweet_count,
            }
            for row in rows
        ]
