"""Pydantic schemas for AI models."""
from datetime import datetime
from pydantic import BaseModel


class ModelBase(BaseModel):
    """Base model schema."""

    name: str
    search_query: str
    color: str
    enabled: bool = True


class ModelCreate(ModelBase):
    """Schema for creating a model."""

    pass


class ModelResponse(ModelBase):
    """Schema for model responses."""

    id: int
    created_at: datetime

    class Config:
        from_attributes = True
