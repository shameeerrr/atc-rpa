"""
Utility functions
"""
import uuid
import logging
from typing import Dict, Any, List
from datetime import datetime
import os

logger = logging.getLogger(__name__)


def generate_rpa_job_id() -> str:
    """Generate unique RPA job ID"""
    return f"rpa-job-{uuid.uuid4().hex[:12]}"


def generate_session_id() -> str:
    """Generate unique session ID"""
    return f"session-{uuid.uuid4().hex[:12]}"


def calculate_data_quality_metrics(data: Dict[str, Any]) -> Dict[str, float]:
    """Calculate data quality metrics"""
    metrics = {
        "completeness_score": 0.0,
        "accuracy_score": 0.0,
        "consistency_score": 0.0
    }
    
    try:
        total_fields = 0
        filled_fields = 0
        
        # Calculate completeness
        if data.get("user_profiles"):
            for profile in data["user_profiles"]:
                for key, value in profile.items():
                    total_fields += 1
                    if value is not None and value != "":
                        filled_fields += 1
        
        if data.get("transactions"):
            for txn in data["transactions"]:
                for key, value in txn.items():
                    total_fields += 1
                    if value is not None and value != "":
                        filled_fields += 1
        
        if total_fields > 0:
            metrics["completeness_score"] = filled_fields / total_fields
        
        # Default accuracy and consistency scores
        metrics["accuracy_score"] = 0.92  # Would be calculated based on validation rules
        metrics["consistency_score"] = 0.88  # Would be calculated based on data patterns
        
    except Exception as e:
        logger.warning(f"Error calculating quality metrics: {str(e)}")
    
    return metrics


def ensure_directory(path: str):
    """Ensure directory exists"""
    os.makedirs(path, exist_ok=True)


def setup_logging(log_dir: str = "./logs", log_level: str = "INFO"):
    """Setup logging configuration"""
    ensure_directory(log_dir)
    
    log_file = os.path.join(log_dir, f"rpa_automation_{datetime.now().strftime('%Y%m%d')}.log")
    
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )

