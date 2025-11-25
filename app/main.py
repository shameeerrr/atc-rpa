"""
Main FastAPI application
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router
from app.api.monitoring_routes import router as monitoring_router
# Database removed - no database storage
# from app.database import engine, Base
from app.config import settings
from app.utils import setup_logging
import logging

# Setup logging
setup_logging(settings.LOG_DIR, settings.LOG_LEVEL)
logger = logging.getLogger(__name__)

# Database initialization removed - no database storage
# Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="Service B - RPA Automation Orchestrator",
    description="RPA automation orchestrator with data extraction and storage",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(router)
app.include_router(monitoring_router)


@app.on_event("startup")
async def startup_event():
    """Application startup"""
    logger.info("Service B - RPA Automation Orchestrator starting up")
    logger.info("Mode: Print-only (no database storage, no callbacks)")
    logger.info(f"Redis: {settings.REDIS_URL}")


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown"""
    logger.info("Service B - RPA Automation Orchestrator shutting down")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=True
    )

