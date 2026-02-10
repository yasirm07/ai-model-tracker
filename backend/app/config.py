"""Application configuration using pydantic-settings."""
from typing import Union
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database
    database_url: str = "postgresql+asyncpg://localhost:5432/ai_tracker"

    # Apify
    apify_api_key: str = ""

    # Scheduler
    scheduler_enabled: bool = True

    # Scraping Configuration (COST OPTIMIZATION)
    # Adjust these to control your Apify costs
    scrape_tweets_per_model: int = 50  # Reduced from 200 (saves 75%)
    scrape_days_back: int = 1
    scrape_frequency_hours: int = 24  # How often to scrape (24 = daily)

    # Sampling strategy
    enable_smart_sampling: bool = True  # Use engagement-based sampling
    min_engagement_threshold: int = 10  # Skip tweets with < 10 total engagements

    # Model prioritization (scrape more for important models)
    priority_models: Union[list[str], str] = ["GPT", "Claude"]  # Get more tweets for these
    priority_model_multiplier: float = 1.5  # 50% more tweets for priority models

    # Environment
    environment: str = "development"

    # CORS
    cors_origins: Union[list[str], str] = ["*"]

    @field_validator("priority_models", mode="before")
    @classmethod
    def parse_priority_models(cls, v):
        """Parse comma-separated string or list."""
        if isinstance(v, str):
            return [model.strip() for model in v.split(",") if model.strip()]
        return v

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, v):
        """Parse comma-separated string or list."""
        if isinstance(v, str):
            if v == "*":
                return ["*"]
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )


settings = Settings()
