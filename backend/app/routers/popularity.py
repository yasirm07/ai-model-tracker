"""Router for popularity/trend data endpoints."""
from datetime import date, datetime, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.model import Model
from app.schemas.popularity import TimeSeriesResponse, LatestResponse, LatestScore, DataPoint
from app.services.popularity_service import PopularityService

router = APIRouter()


@router.get("/timeseries", response_model=TimeSeriesResponse)
async def get_timeseries_data(
    start_date: Optional[date] = Query(None, description="Start date (defaults to 30 days ago)"),
    end_date: Optional[date] = Query(None, description="End date (defaults to today)"),
    model_ids: Optional[str] = Query(None, description="Comma-separated model IDs (defaults to all)"),
    db: AsyncSession = Depends(get_db),
):
    """
    Get time-series popularity data for AI models.

    This is the main endpoint for the chart visualization.

    Args:
        start_date: Start date for data (default: 30 days ago)
        end_date: End date for data (default: today)
        model_ids: Comma-separated list of model IDs to include

    Returns:
        Time series data for each model
    """
    # Set default date range
    if not end_date:
        end_date = date.today()
    if not start_date:
        start_date = end_date - timedelta(days=30)

    # Convert to datetime
    start_dt = datetime.combine(start_date, datetime.min.time())
    end_dt = datetime.combine(end_date, datetime.max.time())

    # Get models to include
    query = select(Model).where(Model.enabled == True)

    if model_ids:
        try:
            ids = [int(x.strip()) for x in model_ids.split(",")]
            query = query.where(Model.id.in_(ids))
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid model_ids format")

    result = await db.execute(query.order_by(Model.name))
    models = result.scalars().all()

    if not models:
        raise HTTPException(status_code=404, detail="No models found")

    # Get volume-based popularity data for each model
    popularity_service = PopularityService(db)
    data = {}

    for model in models:
        daily_data = await popularity_service.get_daily_aggregates(
            model_id=model.id,
            start_date=start_dt,
            end_date=end_dt,
        )

        # Convert to DataPoint schema
        data_points = [
            DataPoint(
                date=item["date"],
                score=item["score"],
                tweet_count=item["tweet_count"],
            )
            for item in daily_data
        ]

        data[model.name] = data_points

    return TimeSeriesResponse(
        start_date=start_date,
        end_date=end_date,
        data=data,
    )


@router.get("/latest", response_model=LatestResponse)
async def get_latest_scores(
    db: AsyncSession = Depends(get_db),
):
    """
    Get the latest popularity scores and rankings.

    Returns current scores with 24h trends.

    Returns:
        Latest scores for all models
    """
    from sqlalchemy import func, and_

    # Get all enabled models
    result = await db.execute(
        select(Model).where(Model.enabled == True).order_by(Model.name)
    )
    models = result.scalars().all()

    popularity_service = PopularityService(db)
    scores = []

    # Get today and yesterday's data
    today = datetime.now().date()
    yesterday = today - timedelta(days=1)

    for model in models:
        # Get today's volume-based score
        today_data = await popularity_service.get_daily_aggregates(
            model_id=model.id,
            start_date=datetime.combine(today, datetime.min.time()),
            end_date=datetime.combine(today, datetime.max.time()),
        )

        # Get yesterday's volume-based score for trend
        yesterday_data = await popularity_service.get_daily_aggregates(
            model_id=model.id,
            start_date=datetime.combine(yesterday, datetime.min.time()),
            end_date=datetime.combine(yesterday, datetime.max.time()),
        )

        today_score = today_data[0]["score"] if today_data else 0.0
        yesterday_score = yesterday_data[0]["score"] if yesterday_data else 0.0

        trend_value = today_score - yesterday_score
        trend_str = f"+{trend_value:.1f}" if trend_value >= 0 else f"{trend_value:.1f}"

        scores.append({
            "model": model.name,
            "score": today_score,
            "trend": trend_str,
        })

    # Sort by score descending and add ranks
    scores.sort(key=lambda x: x["score"], reverse=True)

    latest_scores = [
        LatestScore(
            model=s["model"],
            score=s["score"],
            trend=s["trend"],
            rank=idx + 1,
        )
        for idx, s in enumerate(scores)
    ]

    return LatestResponse(
        timestamp=datetime.utcnow(),
        scores=latest_scores,
    )
