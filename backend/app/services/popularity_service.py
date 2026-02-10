"""Service for calculating popularity scores based on tweet volume."""
from datetime import datetime
from math import log10
from typing import List, Dict
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func

from app.models.volume_stats import DailyVolumeStats


class PopularityService:
    """Service for calculating volume-based popularity scores."""

    def __init__(self, db: AsyncSession):
        """Initialize popularity service."""
        self.db = db

    async def get_daily_aggregates(
        self,
        model_id: int,
        start_date: datetime,
        end_date: datetime,
    ) -> List[Dict]:
        """
        Get daily popularity scores based on tweet volume.

        Args:
            model_id: ID of the model to get scores for
            start_date: Start of date range
            end_date: End of date range

        Returns:
            List of dicts with {date, score, tweet_count}
        """
        # Get volume data for the date range
        result = await self.db.execute(
            select(DailyVolumeStats)
            .where(
                and_(
                    DailyVolumeStats.model_id == model_id,
                    DailyVolumeStats.date >= start_date.date(),
                    DailyVolumeStats.date <= end_date.date(),
                )
            )
            .order_by(DailyVolumeStats.date)
        )
        volume_stats = result.scalars().all()

        if not volume_stats:
            return []

        # Convert volume to popularity score (0-100 scale)
        daily_scores = []
        for stat in volume_stats:
            # Use log scale to convert volume to 0-100 score
            # Log scale because going from 10 to 100 tweets is more significant
            # than going from 10,000 to 10,090 tweets
            volume = stat.total_tweets_found

            # Max expected volume is ~10,000 tweets/day for very popular models
            # Scale everything relative to this
            if volume > 0:
                score = (log10(volume + 1) / log10(10001)) * 100
            else:
                score = 0.0

            daily_scores.append({
                "date": stat.date,
                "score": round(score, 2),
                "tweet_count": stat.total_tweets_found,
            })

        return daily_scores

    async def get_latest_volume_stats(self, model_id: int) -> Dict:
        """
        Get the most recent volume stats for a model.

        Args:
            model_id: ID of the model

        Returns:
            Dictionary with latest volume data
        """
        result = await self.db.execute(
            select(DailyVolumeStats)
            .where(DailyVolumeStats.model_id == model_id)
            .order_by(DailyVolumeStats.date.desc())
            .limit(1)
        )
        latest = result.scalar_one_or_none()

        if not latest:
            return {"volume": 0, "score": 0.0, "date": None}

        volume = latest.total_tweets_found
        score = (log10(volume + 1) / log10(10001)) * 100 if volume > 0 else 0.0

        return {
            "volume": volume,
            "score": round(score, 2),
            "date": latest.date,
        }
