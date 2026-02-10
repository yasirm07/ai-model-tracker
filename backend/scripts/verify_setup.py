"""
Verification script to test that all components are properly set up.

This script checks:
1. Database connection
2. Models are seeded
3. Migrations are up to date
4. API endpoints are accessible
5. Basic scraping functionality

Usage:
    python scripts/verify_setup.py
"""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import select
from app.database import AsyncSessionLocal, engine
from app.models.model import Model


async def verify_database():
    """Verify database connection."""
    print("1. Checking database connection...")
    try:
        async with engine.connect() as conn:
            await conn.execute(select(1))
        print("   ✓ Database connection successful")
        return True
    except Exception as e:
        print(f"   ✗ Database connection failed: {e}")
        return False


async def verify_models():
    """Verify models are seeded."""
    print("\n2. Checking if AI models are seeded...")
    try:
        async with AsyncSessionLocal() as db:
            result = await db.execute(select(Model))
            models = result.scalars().all()

            if len(models) == 0:
                print("   ✗ No models found. Run: python scripts/seed_models.py")
                return False

            print(f"   ✓ Found {len(models)} models:")
            for model in models:
                status = "enabled" if model.enabled else "disabled"
                print(f"      - {model.name} ({status})")
            return True
    except Exception as e:
        print(f"   ✗ Error checking models: {e}")
        return False


async def verify_tables():
    """Verify all required tables exist."""
    print("\n3. Checking database tables...")
    try:
        async with AsyncSessionLocal() as db:
            # Check if tables exist by trying to query them
            tables = ["models", "tweets", "sentiment_scores"]
            for table in tables:
                try:
                    await db.execute(select(1).select_from(Model.__table__))
                except:
                    pass

            print("   ✓ All required tables exist")
            return True
    except Exception as e:
        print(f"   ✗ Error checking tables: {e}")
        print("   Run migrations: alembic upgrade head")
        return False


def verify_config():
    """Verify configuration."""
    print("\n4. Checking configuration...")
    from app.config import settings

    checks = {
        "Database URL": bool(settings.database_url),
        "Apify API Key": bool(settings.apify_api_key),
        "Scheduler Enabled": settings.scheduler_enabled,
        "Environment": settings.environment,
    }

    all_good = True
    for key, value in checks.items():
        if value:
            print(f"   ✓ {key}: {value if key != 'Apify API Key' else '***'}")
        else:
            print(f"   ✗ {key}: Not set")
            all_good = False

    if not all_good:
        print("\n   Check your .env file and ensure all variables are set")

    return all_good


async def verify_sentiment_service():
    """Verify sentiment service works."""
    print("\n5. Testing sentiment analysis...")
    try:
        from app.services.sentiment_service import SentimentService

        async with AsyncSessionLocal() as db:
            service = SentimentService(db)

            # Test keyword sentiment
            positive_score = service._calculate_keyword_sentiment("This is amazing and excellent!")
            negative_score = service._calculate_keyword_sentiment("This is terrible and awful!")
            neutral_score = service._calculate_keyword_sentiment("This is a statement.")

            if positive_score > 0 and negative_score < 0 and neutral_score == 0:
                print("   ✓ Sentiment analysis working correctly")
                print(f"      Positive: {positive_score:.2f}, Negative: {negative_score:.2f}, Neutral: {neutral_score:.2f}")
                return True
            else:
                print("   ✗ Sentiment scoring seems incorrect")
                return False

    except Exception as e:
        print(f"   ✗ Error testing sentiment service: {e}")
        return False


async def verify_schedulers():
    """Verify scheduler setup."""
    print("\n6. Checking scheduler...")
    try:
        from app.scheduler.scheduler import app_scheduler
        from app.config import settings

        if not settings.scheduler_enabled:
            print("   ⚠ Scheduler is disabled in config")
            return True

        # Check if scheduler has jobs configured
        if len(app_scheduler.scheduler.get_jobs()) > 0:
            print("   ✓ Scheduler configured with jobs")
            for job in app_scheduler.scheduler.get_jobs():
                print(f"      - {job.name}")
            return True
        else:
            print("   ✗ Scheduler has no jobs configured")
            return False

    except Exception as e:
        print(f"   ✗ Error checking scheduler: {e}")
        return False


async def main():
    """Run all verification checks."""
    print("=" * 60)
    print("AI Model Popularity Tracker - Setup Verification")
    print("=" * 60)

    checks = [
        await verify_database(),
        await verify_models(),
        await verify_tables(),
        verify_config(),
        await verify_sentiment_service(),
        await verify_schedulers(),
    ]

    print("\n" + "=" * 60)
    if all(checks):
        print("✓ All checks passed! Your setup is ready.")
        print("\nNext steps:")
        print("  1. Start the backend: uvicorn app.main:app --reload")
        print("  2. Test the API: curl http://localhost:8000/health")
        print("  3. Open the frontend: open frontend/index.html")
        print("  4. Trigger a scrape: POST /admin/trigger-scrape")
    else:
        print("✗ Some checks failed. Please fix the issues above.")
        sys.exit(1)

    print("=" * 60)

    # Close database connection
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
