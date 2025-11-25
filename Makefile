.PHONY: help install run worker init-db test clean docker-build docker-up docker-down

help:
	@echo "Service B - RPA Automation Orchestrator"
	@echo ""
	@echo "Available commands:"
	@echo "  make install      - Install dependencies"
	@echo "  make init-db      - Initialize database tables"
	@echo "  make run          - Start FastAPI server"
	@echo "  make worker       - Start Celery worker"
	@echo "  make docker-build - Build Docker image"
	@echo "  make docker-up    - Start services with Docker Compose"
	@echo "  make docker-down  - Stop Docker Compose services"
	@echo "  make clean        - Clean temporary files"

install:
	pip install -r requirements.txt

init-db:
	python scripts/init_db.py

run:
	uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

worker:
	celery -A app.celery_app worker --loglevel=info --concurrency=4

docker-build:
	docker-compose build

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

clean:
	find . -type d -name __pycache__ -exec rm -r {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete

