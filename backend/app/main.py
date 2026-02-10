"""Main FastAPI application."""
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import engine
from app.scheduler.scheduler import app_scheduler
from app.routers import models, popularity, admin


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    print("Starting AI Model Popularity Tracker...")

    # Initialize scheduler
    if settings.scheduler_enabled:
        app_scheduler.start()

    yield

    # Shutdown
    print("Shutting down...")
    app_scheduler.shutdown()
    await engine.dispose()


app = FastAPI(
    title="AI Model Popularity Tracker",
    description="Track AI model popularity based on Twitter sentiment",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "ok",
        "app": "AI Model Popularity Tracker",
        "timestamp": datetime.utcnow().isoformat(),
        "environment": settings.environment,
    }


# Include routers
app.include_router(models.router, prefix="/models", tags=["models"])
app.include_router(popularity.router, prefix="/popularity", tags=["popularity"])
app.include_router(admin.router, prefix="/admin", tags=["admin"])
