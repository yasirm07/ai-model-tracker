"""
Backfill script for populating historical data.

This script scrapes tweets from the past N days for all models
and calculates sentiment scores.

Usage:
    python scripts/backfill_historical_data.py --days 30
"""
import asyncio
import argparse
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from datetime import datetime
from sqlalchemy import select

from app.database import AsyncSessionLocal
from app.models.model import Model
from app.services.scraper_service import ScraperService


async def backfill_data(days_back: int, max_tweets_per_day: int):
    """
    Backfill historical data for all models.

    Args:
        days_back: Number of days to backfill
        max_tweets_per_day: Maximum tweets to fetch per day per model
    """
    print(f"Starting backfill for {days_back} days...")
    print(f"Max tweets per day: {max_tweets_per_day}")
    print("-" * 60)

    async with AsyncSessionLocal() as db:
        # Get all enabled models
        result = await db.execute(
            select(Model).where(Model.enabled == True)
        )
        models = result.scalars().all()

        print(f"Found {len(models)} enabled models")
        print()

        scraper = ScraperService(db)
        total_new_tweets = 0

        try:
            # Process each model
            for model in models:
                print(f"Processing {model.name}...")

                # Scrape historical data
                result = await scraper.scrape_model(
                    model=model,
                    max_tweets=max_tweets_per_day * days_back,
                    days_back=days_back,
                )

                if result.get("success"):
                    new_tweets = result.get("new_tweets", 0)
                    total_new_tweets += new_tweets

                    print(f"  ✓ {new_tweets} new tweets")
                    print(f"  ✓ {result.get('sentiment_calculated', 0)} sentiment scores calculated")
                    print(f"  ✓ Duration: {result.get('duration_seconds', 0):.1f}s")
                else:
                    print(f"  ✗ Failed: {result.get('error', 'Unknown error')}")

                print()

                # Rate limiting - wait between models to avoid API limits
                await asyncio.sleep(2)

        finally:
            await scraper.close()

        print("-" * 60)
        print(f"Backfill complete!")
        print(f"Total new tweets: {total_new_tweets}")
        print(f"Timestamp: {datetime.utcnow().isoformat()}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Backfill historical Twitter data for AI models"
    )
    parser.add_argument(
        "--days",
        type=int,
        default=30,
        help="Number of days to backfill (default: 30)",
    )
    parser.add_argument(
        "--tweets-per-day",
        type=int,
        default=50,
        help="Max tweets per day per model (default: 50)",
    )

    args = parser.parse_args()

    # Validate arguments
    if args.days < 1 or args.days > 365:
        print("Error: --days must be between 1 and 365")
        sys.exit(1)

    if args.tweets_per_day < 1 or args.tweets_per_day > 1000:
        print("Error: --tweets-per-day must be between 1 and 1000")
        sys.exit(1)

    # Run backfill
    asyncio.run(backfill_data(args.days, args.tweets_per_day))


if __name__ == "__main__":
    main()
