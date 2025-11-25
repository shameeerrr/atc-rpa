"""
API routes for Service B
"""
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from app.database import get_db
from app.models import RPAJob, ExtractionSession, UserProfileData, TransactionData
from app.schemas import (
    TriggerRPARequest,
    TriggerRPAResponse,
    JobInformation,
    StatusResponse,
    ExtractionSessionData
)
from app.security import verify_api_key
from app.tasks import execute_rpa_extraction
from app.utils import generate_rpa_job_id
# Webhook client removed - no callback logic
# from app.webhook_client import WebhookClient
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post(
    "/api/trigger-rpa-extraction",
    response_model=TriggerRPAResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Trigger RPA extraction job",
    description="Receives automation request from Service A and queues RPA extraction job"
)
async def trigger_rpa_extraction(
    request: TriggerRPARequest,
    background_tasks: BackgroundTasks,
    api_key: str = Depends(verify_api_key)
    # db: Session = Depends(get_db)  # Removed - no database storage
):
    """
    Trigger RPA extraction job
    """
    try:
        # Generate RPA job ID (NO DATABASE STORAGE)
        rpa_job_id = generate_rpa_job_id()
        
        logger.info(f"Received RPA extraction request: {rpa_job_id}")
        logger.info(f"Request ID: {request.automation_request.request_id}")
        logger.info(f"Source Service: {request.automation_request.source_service}")
        
        # Prepare job data for Celery task (NO DATABASE STORAGE, NO CALLBACKS)
        job_data = {
            "rpa_job_id": rpa_job_id,
            "automation_request": request.automation_request.dict(),
            "automation_parameters": request.automation_parameters.dict()
            # Callback configuration removed - no webhook notifications
        }
        
        # Credentials are expected to be already encrypted from Service A
        # Pass them through as-is
        if request.automation_parameters.credentials:
            creds_dict = {
                "password": request.automation_parameters.credentials.password
            }
            if request.automation_parameters.credentials.username:
                creds_dict["username"] = request.automation_parameters.credentials.username
            if request.automation_parameters.credentials.sales_channel_code:
                creds_dict["sales_channel_code"] = request.automation_parameters.credentials.sales_channel_code
            job_data["automation_parameters"]["credentials"] = creds_dict
        
        # Include policy parameters if provided
        if request.automation_parameters.policy_parameters:
            job_data["automation_parameters"]["policy_parameters"] = request.automation_parameters.policy_parameters.dict()
        
        # Queue job with priority
        priority_map = {
            "urgent": 1,
            "high": 2,
            "normal": 3,
            "low": 4
        }
        
        task_priority = priority_map.get(request.automation_request.priority.value, 3)
        
        # Execute task asynchronously
        task = execute_rpa_extraction.apply_async(
            args=[job_data],
            priority=task_priority
        )
        
        # Calculate estimated start time (simplified)
        estimated_start = datetime.utcnow()
        
        # Callback logic removed - no webhook notifications
        
        return TriggerRPAResponse(
            status="automation_queued",
            message="RPA extraction job has been queued successfully",
            job_information=JobInformation(
                rpa_job_id=rpa_job_id,
                queue_position=0,  # Would be calculated from actual queue
                estimated_start_time=estimated_start,
                status_endpoint=f"/api/job-status/{rpa_job_id}"
            )
        )
        
    except Exception as e:
        logger.error(f"Error triggering RPA extraction: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to queue RPA job: {str(e)}"
        )


@router.get(
    "/api/job-status/{rpa_job_id}",
    response_model=StatusResponse,
    summary="Get job status",
    description="Retrieve current status of an RPA extraction job"
)
async def get_job_status(
    rpa_job_id: str,
    api_key: str = Depends(verify_api_key),
    db: Session = Depends(get_db)
):
    """Get status of RPA job"""
    try:
        job = db.query(RPAJob).filter(RPAJob.rpa_job_id == rpa_job_id).first()
        
        if not job:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Job {rpa_job_id} not found"
            )
        
        # Get latest extraction session if exists
        session = db.query(ExtractionSession).filter(
            ExtractionSession.rpa_job_id == job.id
        ).first()
        
        progress = None
        records_processed = None
        
        if session:
            records_processed = session.records_processed
            if job.status == "completed" and session.records_processed:
                progress = 100.0
            elif job.status == "running":
                # Estimate progress (simplified)
                progress = 50.0
        
        return StatusResponse(
            rpa_job_id=rpa_job_id,
            status=job.status,
            progress_percentage=progress,
            current_step=job.status,
            records_processed=records_processed,
            estimated_completion=job.estimated_start_time,
            error_message=job.error_message
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting job status: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get job status: {str(e)}"
        )


@router.get(
    "/api/extracted-data/{session_id}",
    response_model=ExtractionSessionData,
    summary="Get extracted data",
    description="Retrieve extracted data for a completed session"
)
async def get_extracted_data(
    session_id: str,
    api_key: str = Depends(verify_api_key),
    db: Session = Depends(get_db)
):
    """Get extracted data for session"""
    try:
        session = db.query(ExtractionSession).filter(
            ExtractionSession.session_id == session_id
        ).first()
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Session {session_id} not found"
            )
        
        # Get user profiles
        user_profiles = db.query(UserProfileData).filter(
            UserProfileData.extraction_session_id == session.id
        ).all()
        
        profiles_data = []
        for profile in user_profiles:
            profiles_data.append({
                "user_id": profile.user_id,
                "personal_info": profile.personal_info,
                "account_details": profile.account_details,
                "preferences": profile.preferences,
                "activity_logs": profile.activity_logs,
                "subscription_details": profile.subscription_details
            })
        
        # Get transactions
        transactions = db.query(TransactionData).filter(
            TransactionData.extraction_session_id == session.id
        ).all()
        
        transactions_data = []
        for txn in transactions:
            transactions_data.append({
                "transaction_id": txn.transaction_id,
                "user_id": txn.user_id,
                "transaction_date": txn.transaction_date.isoformat() if txn.transaction_date else None,
                "amount": txn.amount,
                "currency": txn.currency,
                "type": txn.transaction_type,
                "description": txn.description
            })
        
        return ExtractionSessionData(
            extraction_session={
                "rpa_job_id": session.rpa_job.rpa_job_id,
                "source_website": session.source_website,
                "extraction_start_time": session.extraction_start_time.isoformat(),
                "extraction_end_time": session.extraction_end_time.isoformat() if session.extraction_end_time else None,
                "records_processed": session.records_processed
            },
            extracted_data={
                "user_profiles": profiles_data,
                "transactions": transactions_data,
                "additional_data": {}
            },
            extraction_metadata={
                "data_quality_metrics": session.data_quality_metrics,
                "automation_metrics": session.automation_metrics,
                "evidence_files": session.evidence_files
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting extracted data: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get extracted data: {str(e)}"
        )


@router.get(
    "/health",
    summary="Health check",
    description="Service health check endpoint"
)
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Service B - RPA Automation Orchestrator",
        "timestamp": datetime.utcnow().isoformat()
    }

