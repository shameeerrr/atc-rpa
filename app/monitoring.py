"""
Monitoring and analytics components
"""
from typing import Dict, List, Any
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from app.models import RPAJob, ExtractionSession, ErrorLog, AuditLog
import logging

logger = logging.getLogger(__name__)


class MonitoringService:
    """Service for monitoring and analytics"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_performance_metrics(self, days: int = 7) -> Dict[str, Any]:
        """Get performance metrics for the last N days"""
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # Job statistics
        total_jobs = self.db.query(RPAJob).filter(
            RPAJob.requested_at >= start_date
        ).count()
        
        completed_jobs = self.db.query(RPAJob).filter(
            and_(
                RPAJob.requested_at >= start_date,
                RPAJob.status == "completed"
            )
        ).count()
        
        failed_jobs = self.db.query(RPAJob).filter(
            and_(
                RPAJob.requested_at >= start_date,
                RPAJob.status == "failed"
            )
        ).count()
        
        success_rate = (completed_jobs / total_jobs * 100) if total_jobs > 0 else 0
        
        # Average extraction duration
        avg_duration = self.db.query(
            func.avg(ExtractionSession.extraction_duration_seconds)
        ).filter(
            and_(
                ExtractionSession.extraction_start_time >= start_date,
                ExtractionSession.extraction_duration_seconds.isnot(None)
            )
        ).scalar() or 0
        
        # Total records extracted
        total_records = self.db.query(
            func.sum(ExtractionSession.records_processed)
        ).filter(
            ExtractionSession.extraction_start_time >= start_date
        ).scalar() or 0
        
        # Error statistics
        total_errors = self.db.query(ErrorLog).filter(
            and_(
                ErrorLog.timestamp >= start_date,
                ErrorLog.resolved == False
            )
        ).count()
        
        return {
            "period_days": days,
            "total_jobs": total_jobs,
            "completed_jobs": completed_jobs,
            "failed_jobs": failed_jobs,
            "success_rate_percentage": round(success_rate, 2),
            "average_extraction_duration_seconds": round(avg_duration, 2),
            "total_records_extracted": total_records,
            "total_unresolved_errors": total_errors,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def get_job_status_distribution(self) -> Dict[str, int]:
        """Get distribution of job statuses"""
        statuses = self.db.query(
            RPAJob.status,
            func.count(RPAJob.id)
        ).group_by(RPAJob.status).all()
        
        return {status: count for status, count in statuses}
    
    def get_error_summary(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get summary of recent errors"""
        errors = self.db.query(ErrorLog).filter(
            ErrorLog.resolved == False
        ).order_by(
            ErrorLog.timestamp.desc()
        ).limit(limit).all()
        
        return [
            {
                "error_type": error.error_type,
                "error_message": error.error_message[:200],  # Truncate
                "severity": error.severity,
                "timestamp": error.timestamp.isoformat(),
                "rpa_job_id": error.rpa_job.rpa_job_id if error.rpa_job else None
            }
            for error in errors
        ]
    
    def get_extraction_analytics(self, extraction_type: str = None) -> Dict[str, Any]:
        """Get analytics on extracted data"""
        query = self.db.query(ExtractionSession)
        
        if extraction_type:
            query = query.filter(ExtractionSession.extraction_type == extraction_type)
        
        sessions = query.all()
        
        if not sessions:
            return {
                "total_sessions": 0,
                "average_records_per_session": 0,
                "average_duration_seconds": 0,
                "average_success_rate": 0
            }
        
        total_sessions = len(sessions)
        total_records = sum(s.records_processed or 0 for s in sessions)
        total_duration = sum(s.extraction_duration_seconds or 0 for s in sessions)
        total_success_rate = sum(s.success_rate or 0 for s in sessions)
        
        return {
            "total_sessions": total_sessions,
            "average_records_per_session": round(total_records / total_sessions, 2),
            "average_duration_seconds": round(total_duration / total_sessions, 2),
            "average_success_rate": round(total_success_rate / total_sessions, 4)
        }

