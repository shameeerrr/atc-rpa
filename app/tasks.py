"""
Celery tasks for RPA automation jobs
"""
from typing import Dict, Any
import logging
import json
from datetime import datetime
from app.celery_app import celery_app
# Database imports removed - no database storage
# from sqlalchemy.orm import Session
# from app.database import SessionLocal
# Database models imported but not used (no database storage)
# from app.models import RPAJob, ExtractionSession, UserProfileData, TransactionData, AuditLog, ErrorLog
from app.rpa_engine import RPAAutomationEngine
from app.data_processor import DataProcessor
# Webhook client removed - no callback logic
# from app.webhook_client import WebhookClient
from app.utils import calculate_data_quality_metrics, generate_session_id

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, name="rpa_automation.execute_extraction")
def execute_rpa_extraction(self, job_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Execute RPA extraction job (NO DATABASE STORAGE - prints response only)
    """
    rpa_job_id = job_data.get("rpa_job_id")
    
    try:
        # Skip database operations - just print response
        logger.info(f"Starting RPA extraction for job: {rpa_job_id}")
        
        # Extract parameters
        params = job_data.get("automation_parameters", {})
        target_website = params.get("target_website")
        extraction_type = params.get("extraction_type")
        credentials = params.get("credentials")
        policy_params = params.get("policy_parameters")
        data_points = params.get("data_points_to_extract", [])
        max_records = params.get("max_records", 1000)
        timeout_minutes = params.get("timeout_minutes", 30)
        
        # Determine insurer name if policy parameters provided
        insurer_name = None
        if policy_params:
            insurer_name = policy_params.get("insurer_name")
            # Set target website based on insurer if not provided
            if not target_website:
                if insurer_name and "national" in insurer_name.lower():
                    target_website = "https://nicportal.nic.co.in/nicportal/signin/login/broker"
                elif insurer_name and "united" in insurer_name.lower():
                    target_website = "https://www.uiic.co.in/web/"
        
        # Generate session ID for tracking (not stored in DB)
        session_id = generate_session_id()
        extraction_start = datetime.utcnow()
        
        logger.info(f"Extraction session started: {session_id}")
        logger.info(f"Target website: {target_website}")
        logger.info(f"Extraction type: {extraction_type}")
        
        # Initialize RPA engine
        rpa_engine = None
        extracted_data = None
        pages_crawled = 0
        errors_encountered = 0
        
        try:
            with RPAAutomationEngine(headless=True, timeout=timeout_minutes * 60) as engine:
                rpa_engine = engine
                
                # Navigate to target website (if not using insurer-specific login)
                if target_website and not insurer_name:
                    engine.driver.get(str(target_website))
                
                # Login if credentials provided
                if credentials:
                    if insurer_name:
                        # Use insurer-specific login
                        login_success = engine.login(str(target_website) if target_website else "", credentials, insurer_name=insurer_name)
                    else:
                        # Use generic login
                        login_success = engine.login(str(target_website), credentials)
                    if not login_success:
                        raise Exception("Login failed")
                
                # Extract data
                if extraction_type == "policy_data" and policy_params:
                    extraction_result = engine.extract_policy_data(
                        policy_params=policy_params,
                        data_points=data_points,
                        max_records=max_records
                    )
                else:
                    extraction_result = engine.extract_data(
                        extraction_type=extraction_type,
                        data_points=data_points,
                        max_records=max_records
                    )
                
                extracted_data = extraction_result.get("extracted_data", {})
                records_processed = extraction_result.get("records_count", 0)
                
                # Handle pagination if needed
                if params.get("pagination_handling") == "auto":
                    pages_crawled = engine.handle_pagination(max_pages=100)
                
                # Take screenshot for evidence
                from app.utils import ensure_directory
                evidence_dir = f"./evidence/{session_id}"
                ensure_directory(evidence_dir)
                screenshot_path = f"{evidence_dir}/screenshot.png"
                engine.take_screenshot(screenshot_path)
                
        except Exception as e:
            errors_encountered += 1
            error_msg = str(e)
            logger.error(f"RPA extraction error: {error_msg}", exc_info=True)
            
            # Print error response
            error_response = {
                "status": "failed",
                "rpa_job_id": rpa_job_id,
                "session_id": session_id,
                "error": error_msg,
                "error_type": type(e).__name__
            }
            
            print("\n" + "="*80)
            print("EXTRACTION ERROR RESPONSE")
            print("="*80)
            print(json.dumps(error_response, indent=2, default=str))
            print("="*80 + "\n")
            
            # Callback logic removed - no webhook notifications
            
            raise
        
        finally:
            if rpa_engine:
                rpa_engine._cleanup_driver()
        
        # Process and validate extracted data
        data_processor = DataProcessor()
        processed_data = data_processor.process_extracted_data(extracted_data, extraction_type)
        
        # Calculate metrics
        extraction_end = datetime.utcnow()
        extraction_duration = int((extraction_end - extraction_start).total_seconds())
        
        data_quality = calculate_data_quality_metrics(processed_data)
        
        # Calculate success rate
        records_count = records_processed
        success_rate = 1.0 if records_count > 0 else 0.0
        
        # Prepare final response (NO DATABASE STORAGE)
        final_response = {
            "status": "completed",
            "rpa_job_id": rpa_job_id,
            "session_id": session_id,
            "extraction_summary": {
                "extraction_start_time": extraction_start.isoformat(),
                "extraction_end_time": extraction_end.isoformat(),
                "extraction_duration_seconds": extraction_duration,
                "records_extracted": records_count,
                "pages_crawled": pages_crawled,
                "errors_encountered": errors_encountered,
                "success_rate": success_rate
            },
            "data_quality_metrics": data_quality,
            "extracted_data": processed_data,
            "automation_metrics": {
                "pages_crawled": pages_crawled,
                "extraction_duration_seconds": extraction_duration,
                "success_rate": success_rate,
                "errors_encountered": errors_encountered
            },
            "evidence_files": [screenshot_path] if 'screenshot_path' in locals() else []
        }
        
        # Print final response
        print("\n" + "="*80)
        print("FINAL EXTRACTION RESPONSE")
        print("="*80)
        print(json.dumps(final_response, indent=2, default=str))
        print("="*80 + "\n")
        
        # Callback logic removed - no webhook notifications
        
        return final_response
        
    except Exception as e:
        logger.error(f"Task execution failed: {str(e)}", exc_info=True)
        
        # Print error response (NO DATABASE STORAGE)
        error_response = {
            "status": "failed",
            "rpa_job_id": rpa_job_id,
            "error": str(e),
            "error_type": type(e).__name__
        }
        
        print("\n" + "="*80)
        print("TASK EXECUTION ERROR")
        print("="*80)
        print(json.dumps(error_response, indent=2, default=str))
        print("="*80 + "\n")
        
        raise

