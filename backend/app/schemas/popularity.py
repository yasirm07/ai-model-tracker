"""Pydantic schemas for popularity data."""
from datetime import date, datetime
from pydantic import BaseModel


class DataPoint(BaseModel):
    """Single data point for a model's popularity."""

    date: date
    score: float
    tweet_count: int


class TimeSeriesResponse(BaseModel):
    """Time series data for multiple models."""

    start_date: date
    end_date: date
    data: dict[str, list[DataPoint]]


class LatestScore(BaseModel):
    """Latest score for a model."""

    model: str
    score: float
    trend: str  # "+2.3" or "-1.5"
    rank: int


class LatestResponse(BaseModel):
    """Latest scores for all models."""

    timestamp: datetime
    scores: list[LatestScore]
