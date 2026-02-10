"""Background jobs for scheduled scraping."""
import asyncio
from datetime import datetime

from app.database import AsyncSessionLocal
from app.services.scraper_service import ScraperService


async def daily_scrape_job():
    """
    Daily job to scrape tweets for all enabled models.
    This runs automatically based on the scheduler configuration.
    Uses smart sampling to reduce costs while maintaining data quality.
    """
    from app.config import settings

    print(f"[{datetime.utcnow().isoformat()}] Starting daily scrape job...")
    print(f"  - Tweets per model: {settings.scrape_tweets_per_model}")
    print(f"  - Smart sampling: {'enabled' if settings.enable_smart_sampling else 'disabled'}")

    async with AsyncSessionLocal() as db:
        scraper = ScraperService(db)

        try:
            results = await scraper.scrape_all_models(
                max_tweets_per_model=settings.scrape_tweets_per_model,
                days_back=settings.scrape_days_back,
            )

            # Log results
            successful = sum(1 for r in results.values() if r.get("success"))
            total_new = sum(r.get("new_tweets", 0) for r in results.values() if r.get("success"))

            print(f"[{datetime.utcnow().isoformat()}] Daily scrape completed:")
            print(f"  - Models scraped: {successful}/{len(results)}")
            print(f"  - New tweets: {total_new}")

            for model_name, result in results.items():
                if result.get("success"):
                    print(f"  - {model_name}: {result.get('new_tweets', 0)} new tweets")
                else:
                    print(f"  - {model_name}: FAILED - {result.get('error', 'Unknown error')}")

        except Exception as e:
            print(f"[{datetime.utcnow().isoformat()}] Daily scrape job failed: {e}")

        finally:
            await scraper.close()


def run_daily_scrape_sync():
    """
    Synchronous wrapper for the async daily scrape job.
    APScheduler requires synchronous functions.
    """
    asyncio.run(daily_scrape_job())
