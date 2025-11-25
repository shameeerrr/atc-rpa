"""
Monitoring and analytics API routes
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.security import verify_api_key
from app.monitoring import MonitoringService
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get(
    "/api/monitoring/performance",
    summary="Get performance metrics",
    description="Retrieve performance metrics for monitoring"
)
async def get_performance_metrics(
    days: int = Query(7, ge=1, le=30, description="Number of days to analyze"),
    api_key: str = Depends(verify_api_key),
    db: Session = Depends(get_db)
):
    """Get performance metrics"""
    try:
        monitoring = MonitoringService(db)
        return monitoring.get_performance_metrics(days=days)
    except Exception as e:
        logger.error(f"Error getting performance metrics: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/api/monitoring/job-status-distribution",
    summary="Get job status distribution",
    description="Get distribution of job statuses"
)
async def get_job_status_distribution(
    api_key: str = Depends(verify_api_key),
    db: Session = Depends(get_db)
):
    """Get job status distribution"""
    try:
        monitoring = MonitoringService(db)
        return monitoring.get_job_status_distribution()
    except Exception as e:
        logger.error(f"Error getting job status distribution: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/api/monitoring/errors",
    summary="Get error summary",
    description="Get summary of recent errors"
)
async def get_error_summary(
    limit: int = Query(10, ge=1, le=100, description="Maximum number of errors to return"),
    api_key: str = Depends(verify_api_key),
    db: Session = Depends(get_db)
):
    """Get error summary"""
    try:
        monitoring = MonitoringService(db)
        return monitoring.get_error_summary(limit=limit)
    except Exception as e:
        logger.error(f"Error getting error summary: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/api/monitoring/extraction-analytics",
    summary="Get extraction analytics",
    description="Get analytics on extracted data"
)
async def get_extraction_analytics(
    extraction_type: str = Query(None, description="Filter by extraction type"),
    api_key: str = Depends(verify_api_key),
    db: Session = Depends(get_db)
):
    """Get extraction analytics"""
    try:
        monitoring = MonitoringService(db)
        return monitoring.get_extraction_analytics(extraction_type=extraction_type)
    except Exception as e:
        logger.error(f"Error getting extraction analytics: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

