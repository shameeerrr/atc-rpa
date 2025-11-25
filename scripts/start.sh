#!/bin/bash
# Startup script for Service B

echo "Starting Service B - RPA Automation Orchestrator"

# Check if Redis is running
if ! redis-cli ping > /dev/null 2>&1; then
    echo "Warning: Redis is not running. Starting Redis..."
    redis-server --daemonize yes
    sleep 2
fi

# Check if PostgreSQL is accessible
# (Add your PostgreSQL check here if needed)

# Initialize database if needed
echo "Initializing database..."
python scripts/init_db.py

# Start Celery worker in background
echo "Starting Celery worker..."
celery -A app.celery_app worker --loglevel=info --concurrency=4 --detach

# Start FastAPI server
echo "Starting FastAPI server..."
python -m app.main

