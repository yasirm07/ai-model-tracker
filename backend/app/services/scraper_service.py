"""Service for orchestrating Twitter scraping and sentiment analysis."""
from datetime import datetime
from typing import Dict, List

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.integrations.apify import ApifyClient
from app.models.model import Model
from app.services.tweet_service import TweetService
from app.services.sentiment_service import SentimentService


class ScraperService:
    """Service for orchestrating the scraping pipeline."""

    def __init__(self, db: AsyncSession):
        """Initialize scraper service."""
        self.db = db
        self.apify_client = ApifyClient()
        self.tweet_service = TweetService(db)
        self.sentiment_service = SentimentService(db)

    async def scrape_all_models(
        self,
        max_tweets_per_model: int = 100,
        days_back: int = 1,
    ) -> Dict[str, Dict]:
        """
        Scrape tweets for all enabled models with smart sampling.

        Args:
            max_tweets_per_model: Max tweets to scrape per model
            days_back: How many days back to search

        Returns:
            Dictionary with results for each model
        """
        from app.config import settings

        # Get all enabled models
        result = await self.db.execute(
            select(Model).where(Model.enabled == True)
        )
        models = result.scalars().all()

        results = {}

        for model in models:
            try:
                # Apply priority model multiplier
                model_max_tweets = max_tweets_per_model
                if settings.priority_models and model.name in settings.priority_models:
                    model_max_tweets = int(max_tweets_per_model * settings.priority_model_multiplier)
                    print(f"[PRIORITY] {model.name} gets {model_max_tweets} tweets (priority model)")
                else:
                    print(f"Scraping tweets for {model.name}...")

                model_results = await self.scrape_model(
                    model=model,
                    max_tweets=model_max_tweets,
                    days_back=days_back,
                )
                results[model.name] = model_results
            except Exception as e:
                print(f"Error scraping {model.name}: {e}")
                results[model.name] = {
                    "success": False,
                    "error": str(e),
                }

        return results

    async def scrape_model(
        self,
        model: Model,
        max_tweets: int = 100,
        days_back: int = 1,
    ) -> Dict:
        """
        Scrape and process tweets for a single model.

        Returns:
            Dictionary with scraping results
        """
        from datetime import date
        from app.models.volume_stats import DailyVolumeStats

        start_time = datetime.utcnow()

        try:
            # 1. Scrape tweets from Twitter via Apify
            tweets, total_found = await self.apify_client.scrape_tweets(
                search_query=model.search_query,
                max_tweets=max_tweets,
                days_back=days_back,
            )

            # 2. Store volume statistics FIRST (this is what drives popularity)
            today = date.today()
            volume_stat = DailyVolumeStats(
                model_id=model.id,
                date=today,
                total_tweets_found=total_found,
                tweets_sampled=len(tweets),
                search_query=model.search_query,
            )
            self.db.add(volume_stat)
            await self.db.commit()

            print(f"  [VOLUME] Found {total_found} tweets for {model.name} (sampled {len(tweets)})")

            # 3. Store tweets in database
            new_count, duplicate_count = await self.tweet_service.store_tweets(
                model_id=model.id,
                tweets=tweets,
            )

            # 4. Calculate sentiment for new tweets (optional, not used for popularity)
            sentiment_count = await self.sentiment_service.process_unscored_tweets(
                model_id=model.id
            )

            end_time = datetime.utcnow()
            duration = (end_time - start_time).total_seconds()

            return {
                "success": True,
                "model": model.name,
                "total_tweets_found": total_found,
                "tweets_sampled": len(tweets),
                "new_tweets": new_count,
                "duplicates": duplicate_count,
                "sentiment_calculated": sentiment_count,
                "duration_seconds": duration,
                "timestamp": end_time.isoformat(),
            }

        except Exception as e:
            print(f"Error in scrape_model for {model.name}: {e}")
            return {
                "success": False,
                "model": model.name,
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat(),
            }

    async def close(self):
        """Close external clients."""
        await self.apify_client.close()
