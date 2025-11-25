#!/usr/bin/env python3
"""
Database initialization script
"""
from app.database import engine, Base
from app.models import (
    RPAJob,
    ExtractionSession,
    UserProfileData,
    TransactionData,
    AuditLog,
    ErrorLog
)
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def init_database():
    """Initialize database tables"""
    try:
        logger.info("Creating database tables...")
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully!")
    except Exception as e:
        logger.error(f"Error creating database tables: {str(e)}")
        raise


if __name__ == "__main__":
    init_database()

