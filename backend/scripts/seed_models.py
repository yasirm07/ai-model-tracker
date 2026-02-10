"""Seed AI models into the database."""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.models import Model


MODELS_TO_SEED = [
    {
        "name": "GPT",
        "search_query": "GPT OR ChatGPT OR OpenAI -filter:retweets",
        "color": "#10B981",
        "enabled": True,
    },
    {
        "name": "Claude",
        "search_query": "Claude OR Claude.ai OR Anthropic -filter:retweets",
        "color": "#F59E0B",
        "enabled": True,
    },
    {
        "name": "Gemini",
        "search_query": "Gemini OR \"Google Gemini\" OR Bard -filter:retweets",
        "color": "#3B82F6",
        "enabled": True,
    },
    {
        "name": "Llama",
        "search_query": "Llama OR LLaMA OR \"Meta AI\" -filter:retweets",
        "color": "#8B5CF6",
        "enabled": True,
    },
    {
        "name": "DeepSeek",
        "search_query": "DeepSeek OR DeepSeek-V3 -filter:retweets",
        "color": "#EF4444",
        "enabled": True,
    },
    {
        "name": "Grok",
        "search_query": "Grok OR xAI OR \"Grok AI\" -filter:retweets",
        "color": "#14B8A6",
        "enabled": True,
    },
]


async def seed_models():
    """Seed models into the database if they don't exist."""
    async with AsyncSessionLocal() as session:
        for model_data in MODELS_TO_SEED:
            # Check if model already exists
            result = await session.execute(
                select(Model).where(Model.name == model_data["name"])
            )
            existing_model = result.scalar_one_or_none()

            if existing_model:
                print(f"✓ Model '{model_data['name']}' already exists")
            else:
                # Create new model
                model = Model(**model_data)
                session.add(model)
                await session.commit()
                print(f"✓ Created model '{model_data['name']}'")

        print(f"\nSeeded {len(MODELS_TO_SEED)} models successfully!")


if __name__ == "__main__":
    asyncio.run(seed_models())
