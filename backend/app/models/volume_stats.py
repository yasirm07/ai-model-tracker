"""Daily volume statistics model."""
from datetime import datetime
from sqlalchemy import Column, Date, DateTime, ForeignKey, Integer, String
from app.database import Base


class DailyVolumeStats(Base):
    """Track daily tweet volume for each model.

    This captures how MANY tweets exist about each model,
    which is a key signal for popularity (beyond just sentiment).
    """

    __tablename__ = "daily_volume_stats"

    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(Integer, ForeignKey("models.id"), nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)

    # Volume metrics
    total_tweets_found = Column(Integer, nullable=False)  # How many tweets matched the search
    tweets_sampled = Column(Integer, nullable=False)      # How many we actually stored

    # Metadata
    search_query = Column(String(200))
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
