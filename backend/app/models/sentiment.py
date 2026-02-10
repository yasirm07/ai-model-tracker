"""Sentiment score database model."""
from sqlalchemy import BigInteger, Column, DateTime, ForeignKey, Integer, Numeric
from app.database import Base


class SentimentScore(Base):
    """Sentiment score for a tweet."""

    __tablename__ = "sentiment_scores"

    id = Column(Integer, primary_key=True, index=True)
    tweet_id = Column(BigInteger, ForeignKey("tweets.id"), nullable=False)
    model_id = Column(Integer, ForeignKey("models.id"), nullable=False, index=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    keyword_sentiment = Column(Numeric(3, 2))  # -1.0 to 1.0
    engagement_score = Column(Numeric(10, 2))
    final_score = Column(Numeric(10, 2), nullable=False)  # 0-100 composite
