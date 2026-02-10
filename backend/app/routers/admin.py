"""Admin endpoints for managing the scraper."""
from typing import Dict

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.services.scraper_service import ScraperService

router = APIRouter()


@router.post("/trigger-scrape", response_model=Dict)
async def trigger_scrape(
    max_tweets: int = 100,
    days_back: int = 1,
    db: AsyncSession = Depends(get_db),
):
    """
    Manually trigger a scraping run for all enabled models.

    Args:
        max_tweets: Maximum tweets to scrape per model (default: 100)
        days_back: Number of days to look back (default: 1)

    Returns:
        Dictionary with results for each model
    """
    scraper = ScraperService(db)

    try:
        results = await scraper.scrape_all_models(
            max_tweets_per_model=max_tweets,
            days_back=days_back,
        )

        # Calculate summary
        total_new = sum(r.get("new_tweets", 0) for r in results.values() if r.get("success"))
        total_processed = sum(r.get("tweets_found", 0) for r in results.values() if r.get("success"))
        successful_models = sum(1 for r in results.values() if r.get("success"))

        return {
            "status": "completed",
            "summary": {
                "models_scraped": successful_models,
                "total_tweets_found": total_processed,
                "new_tweets_stored": total_new,
            },
            "details": results,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Scraping failed: {str(e)}")

    finally:
        await scraper.close()


@router.post("/trigger-scrape/{model_id}", response_model=Dict)
async def trigger_scrape_model(
    model_id: int,
    max_tweets: int = 100,
    days_back: int = 1,
    db: AsyncSession = Depends(get_db),
):
    """
    Manually trigger a scraping run for a specific model.

    Args:
        model_id: ID of the model to scrape
        max_tweets: Maximum tweets to scrape (default: 100)
        days_back: Number of days to look back (default: 1)

    Returns:
        Dictionary with scraping results
    """
    from sqlalchemy import select
    from app.models.model import Model

    # Get the model
    result = await db.execute(select(Model).where(Model.id == model_id))
    model = result.scalar_one_or_none()

    if not model:
        raise HTTPException(status_code=404, detail=f"Model {model_id} not found")

    scraper = ScraperService(db)

    try:
        result = await scraper.scrape_model(
            model=model,
            max_tweets=max_tweets,
            days_back=days_back,
        )

        if not result.get("success"):
            raise HTTPException(status_code=500, detail=result.get("error"))

        return result

    finally:
        await scraper.close()
