#!/bin/bash
set -e

echo "Starting AI Model Popularity Tracker..."

# Run database migrations
echo "Running database migrations..."
alembic upgrade head

# Seed models if needed
echo "Seeding models..."
python scripts/seed_models.py

# Start FastAPI with uvicorn
echo "Starting FastAPI server..."
uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}
