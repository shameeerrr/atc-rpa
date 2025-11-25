"""
Webhook client for notifying Service A
"""
import httpx
import logging
from typing import Optional, Dict, Any
from datetime import datetime
from app.config import settings

logger = logging.getLogger(__name__)


class WebhookClient:
    """Client for sending webhook notifications to Service A"""
    
    def __init__(self):
        self.timeout = settings.WEBHOOK_TIMEOUT
        self.retry_attempts = settings.WEBHOOK_RETRY_ATTEMPTS
    
    def send_completion_notification(
        self,
        webhook_url: str,
        rpa_job_id: str,
        session_id: str,
        total_records: int,
        extraction_type: str
    ) -> bool:
        """Send completion webhook to Service A"""
        payload = {
            "status": "automation_completed",
            "rpa_job_id": rpa_job_id,
            "completion_time": datetime.utcnow().isoformat(),
            "extraction_summary": {
                "total_records_extracted": total_records,
                "data_categories": [extraction_type],
                "storage_status": "success",
                "database_reference": session_id
            },
            "access_information": {
                "data_retrieval_endpoint": f"/api/extracted-data/{session_id}",
                "export_options": ["json", "csv", "excel"]
            }
        }
        
        return self._send_webhook(webhook_url, payload)
    
    def send_error_notification(
        self,
        webhook_url: str,
        rpa_job_id: str,
        error_message: str
    ) -> bool:
        """Send error webhook to Service A"""
        payload = {
            "status": "automation_failed",
            "rpa_job_id": rpa_job_id,
            "error_time": datetime.utcnow().isoformat(),
            "error_message": error_message
        }
        
        return self._send_webhook(webhook_url, payload)
    
    def send_status_update(
        self,
        webhook_url: str,
        rpa_job_id: str,
        status: str,
        progress_percentage: Optional[float] = None,
        current_step: Optional[str] = None
    ) -> bool:
        """Send status update webhook to Service A"""
        payload = {
            "status": "status_update",
            "rpa_job_id": rpa_job_id,
            "update_time": datetime.utcnow().isoformat(),
            "job_status": status,
            "progress_percentage": progress_percentage,
            "current_step": current_step
        }
        
        return self._send_webhook(webhook_url, payload)
    
    def _send_webhook(self, webhook_url: str, payload: Dict[str, Any]) -> bool:
        """Send webhook with retry logic"""
        for attempt in range(self.retry_attempts):
            try:
                with httpx.Client(timeout=self.timeout) as client:
                    response = client.post(
                        webhook_url,
                        json=payload,
                        headers={"Content-Type": "application/json"}
                    )
                    response.raise_for_status()
                    logger.info(f"Webhook sent successfully to {webhook_url}")
                    return True
                    
            except httpx.HTTPError as e:
                logger.warning(
                    f"Webhook attempt {attempt + 1}/{self.retry_attempts} failed: {str(e)}"
                )
                if attempt == self.retry_attempts - 1:
                    logger.error(f"Failed to send webhook after {self.retry_attempts} attempts")
                    return False
                # Wait before retry (exponential backoff)
                import time
                time.sleep(2 ** attempt)
        
        return False

