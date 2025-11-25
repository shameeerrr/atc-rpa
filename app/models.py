"""
Database models for RPA automation orchestrator
"""
from sqlalchemy import Column, String, Integer, DateTime, Text, JSON, Boolean, Float, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from app.database import Base


class RPAJob(Base):
    """Master table tracking all automation requests"""
    __tablename__ = "rpa_jobs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    rpa_job_id = Column(String(100), unique=True, nullable=False, index=True)
    request_id = Column(String(100), nullable=False, index=True)
    source_service = Column(String(50), nullable=False)
    priority = Column(String(20), nullable=False, default="normal")
    status = Column(String(50), nullable=False, default="queued")
    queue_position = Column(Integer, default=0)
    estimated_start_time = Column(DateTime, nullable=True)
    requested_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    extraction_sessions = relationship("ExtractionSession", back_populates="rpa_job", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="rpa_job", cascade="all, delete-orphan")
    error_logs = relationship("ErrorLog", back_populates="rpa_job", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_rpa_jobs_status', 'status'),
        Index('idx_rpa_jobs_priority_status', 'priority', 'status'),
    )


class ExtractionSession(Base):
    """Session details and metadata"""
    __tablename__ = "extraction_sessions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    rpa_job_id = Column(UUID(as_uuid=True), ForeignKey("rpa_jobs.id"), nullable=False)
    session_id = Column(String(100), unique=True, nullable=False, index=True)
    source_website = Column(String(500), nullable=False)
    extraction_type = Column(String(50), nullable=False)
    extraction_start_time = Column(DateTime, nullable=False)
    extraction_end_time = Column(DateTime, nullable=True)
    records_processed = Column(Integer, default=0)
    pages_crawled = Column(Integer, default=0)
    extraction_duration_seconds = Column(Integer, nullable=True)
    success_rate = Column(Float, nullable=True)
    errors_encountered = Column(Integer, default=0)
    data_quality_metrics = Column(JSONB, nullable=True)
    automation_metrics = Column(JSONB, nullable=True)
    evidence_files = Column(JSON, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    rpa_job = relationship("RPAJob", back_populates="extraction_sessions")
    user_profiles = relationship("UserProfileData", back_populates="extraction_session", cascade="all, delete-orphan")
    transactions = relationship("TransactionData", back_populates="extraction_session", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_extraction_sessions_job_id', 'rpa_job_id'),
        Index('idx_extraction_sessions_session_id', 'session_id'),
    )


class UserProfileData(Base):
    """Extracted user information"""
    __tablename__ = "user_profiles_data"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    extraction_session_id = Column(UUID(as_uuid=True), ForeignKey("extraction_sessions.id"), nullable=False)
    user_id = Column(String(100), nullable=False, index=True)
    personal_info = Column(JSONB, nullable=True)
    account_details = Column(JSONB, nullable=True)
    preferences = Column(JSONB, nullable=True)
    activity_logs = Column(JSONB, nullable=True)
    subscription_details = Column(JSONB, nullable=True)
    raw_data = Column(JSONB, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationships
    extraction_session = relationship("ExtractionSession", back_populates="user_profiles")
    
    __table_args__ = (
        Index('idx_user_profiles_user_id', 'user_id'),
        Index('idx_user_profiles_session_id', 'extraction_session_id'),
    )


class TransactionData(Base):
    """Financial and activity transactions"""
    __tablename__ = "transaction_data"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    extraction_session_id = Column(UUID(as_uuid=True), ForeignKey("extraction_sessions.id"), nullable=False)
    transaction_id = Column(String(100), nullable=False, index=True)
    user_id = Column(String(100), nullable=False, index=True)
    transaction_date = Column(DateTime, nullable=False)
    amount = Column(Float, nullable=True)
    currency = Column(String(10), nullable=True)
    transaction_type = Column(String(50), nullable=True)
    description = Column(Text, nullable=True)
    raw_data = Column(JSONB, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationships
    extraction_session = relationship("ExtractionSession", back_populates="transactions")
    
    __table_args__ = (
        Index('idx_transaction_data_transaction_id', 'transaction_id'),
        Index('idx_transaction_data_user_id', 'user_id'),
        Index('idx_transaction_data_date', 'transaction_date'),
        Index('idx_transaction_data_session_id', 'extraction_session_id'),
    )


class AuditLog(Base):
    """Comprehensive audit trail"""
    __tablename__ = "extraction_audit_logs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    rpa_job_id = Column(UUID(as_uuid=True), ForeignKey("rpa_jobs.id"), nullable=False)
    action = Column(String(100), nullable=False)
    entity_type = Column(String(50), nullable=False)
    entity_id = Column(String(100), nullable=True)
    details = Column(JSONB, nullable=True)
    user = Column(String(100), nullable=True)
    ip_address = Column(String(50), nullable=True)
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationships
    rpa_job = relationship("RPAJob", back_populates="audit_logs")
    
    __table_args__ = (
        Index('idx_audit_logs_job_id', 'rpa_job_id'),
        Index('idx_audit_logs_timestamp', 'timestamp'),
        Index('idx_audit_logs_action', 'action'),
    )


class ErrorLog(Base):
    """Detailed error tracking and debugging information"""
    __tablename__ = "error_logs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    rpa_job_id = Column(UUID(as_uuid=True), ForeignKey("rpa_jobs.id"), nullable=True)
    error_type = Column(String(100), nullable=False)
    error_message = Column(Text, nullable=False)
    stack_trace = Column(Text, nullable=True)
    context = Column(JSONB, nullable=True)
    severity = Column(String(20), nullable=False, default="error")
    resolved = Column(Boolean, default=False)
    resolved_at = Column(DateTime, nullable=True)
    resolved_by = Column(String(100), nullable=True)
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationships
    rpa_job = relationship("RPAJob", back_populates="error_logs")
    
    __table_args__ = (
        Index('idx_error_logs_job_id', 'rpa_job_id'),
        Index('idx_error_logs_timestamp', 'timestamp'),
        Index('idx_error_logs_severity', 'severity'),
        Index('idx_error_logs_resolved', 'resolved'),
    )

