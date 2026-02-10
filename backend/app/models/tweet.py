"""Tweet database model."""
from datetime import datetime
from sqlalchemy import BigInteger, Column, DateTime, ForeignKey, Integer, String, Text
from app.database import Base


class Tweet(Base):
    """Raw tweet data from Twitter/X."""

    __tablename__ = "tweets"

    id = Column(BigInteger, primary_key=True)  # Twitter tweet ID
    model_id = Column(Integer, ForeignKey("models.id"), nullable=False, index=True)
    text = Column(Text, nullable=False)
    author = Column(String(100))
    created_at = Column(DateTime, nullable=False, index=True)  # Tweet timestamp
    likes = Column(Integer, default=0)
    retweets = Column(Integer, default=0)
    replies = Column(Integer, default=0)
    url = Column(Text)
    scraped_at = Column(DateTime, default=datetime.utcnow, nullable=False)
