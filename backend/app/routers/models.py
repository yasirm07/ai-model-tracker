"""Router for AI model endpoints."""
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.model import Model
from app.schemas.model import ModelResponse

router = APIRouter()


@router.get("", response_model=List[ModelResponse])
async def list_models(
    enabled_only: bool = False,
    db: AsyncSession = Depends(get_db),
):
    """
    Get list of all tracked AI models.

    Args:
        enabled_only: If True, only return enabled models

    Returns:
        List of AI models
    """
    query = select(Model)

    if enabled_only:
        query = query.where(Model.enabled == True)

    query = query.order_by(Model.name)

    result = await db.execute(query)
    models = result.scalars().all()

    return models


@router.get("/{model_id}", response_model=ModelResponse)
async def get_model(
    model_id: int,
    db: AsyncSession = Depends(get_db),
):
    """
    Get details of a specific AI model.

    Args:
        model_id: ID of the model

    Returns:
        Model details
    """
    result = await db.execute(
        select(Model).where(Model.id == model_id)
    )
    model = result.scalar_one_or_none()

    if not model:
        raise HTTPException(status_code=404, detail=f"Model {model_id} not found")

    return model
