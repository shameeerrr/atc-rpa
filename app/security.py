"""
Security utilities for authentication, encryption, and credential management
"""
from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader
from cryptography.fernet import Fernet
from passlib.context import CryptContext
import base64
import hashlib
from app.config import settings

# API Key Authentication
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_api_key(api_key: str = Security(api_key_header)) -> str:
    """Verify API key from request header"""
    if not api_key or api_key != settings.API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key"
        )
    return api_key


def get_encryption_key() -> bytes:
    """Get or generate encryption key"""
    key = settings.ENCRYPTION_KEY.encode()
    # Ensure key is 32 bytes for Fernet
    if len(key) < 32:
        key = key.ljust(32, b'0')
    elif len(key) > 32:
        key = key[:32]
    return base64.urlsafe_b64encode(key)


def encrypt_credentials(data: str) -> str:
    """Encrypt sensitive data"""
    try:
        f = Fernet(get_encryption_key())
        encrypted = f.encrypt(data.encode())
        return encrypted.decode()
    except Exception as e:
        raise ValueError(f"Encryption failed: {str(e)}")


def decrypt_credentials(encrypted_data: str) -> str:
    """Decrypt sensitive data"""
    try:
        f = Fernet(get_encryption_key())
        decrypted = f.decrypt(encrypted_data.encode())
        return decrypted.decode()
    except Exception as e:
        raise ValueError(f"Decryption failed: {str(e)}")


def hash_password(password: str) -> str:
    """Hash a password"""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)

