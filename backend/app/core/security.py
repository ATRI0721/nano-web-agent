"""
Security utilities for authentication and password management.

Provides JWT token creation/validation and password hashing/verification.
"""

from datetime import datetime, timedelta, timezone
from typing import Any
from jose import jwt
import bcrypt

from app.core.config import config

ALGORITHM = "HS256"


def __create_access_token(subject: str | Any, expires_delta: timedelta) -> str:
    """
    Create a JWT access token with specified expiration.

    Args:
        subject: The subject to encode in the token (typically user ID)
        expires_delta: Time delta until token expiration

    Returns:
        Encoded JWT token string
    """
    expire = datetime.now(timezone.utc) + expires_delta
    to_encode = {"exp": expire, "sub": str(subject)}
    encoded_jwt = jwt.encode(to_encode, config.SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def decode_token(token: str) -> str:
    """
    Decode and validate a JWT access token.

    Args:
        token: JWT token string to decode

    Returns:
        The subject (user ID) from the token payload

    Raises:
        jwt.InvalidTokenError: If token is invalid or malformed
        jwt.ExpiredSignatureError: If token has expired
    """
    payload = jwt.decode(token, config.SECRET_KEY, algorithms=[ALGORITHM])
    expire = datetime.fromtimestamp(payload.get("exp"), timezone.utc)
    if expire < datetime.now(timezone.utc):
        raise jwt.ExpiredSignatureError("Token has expired")
    return payload["sub"]


def create_access_token(subject: str) -> str:
    """
    Create an access token for a user with default expiration.

    Args:
        subject: User identifier to encode in the token

    Returns:
        Encoded JWT access token string
    """
    return __create_access_token(subject, timedelta(minutes=config.ACCESS_TOKEN_EXPIRE_MINUTES))


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain password against a hashed password.

    Args:
        plain_password: The plain text password to verify
        hashed_password: The hashed password to compare against

    Returns:
        True if passwords match, False otherwise
    """
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))


def get_password_hash(password: str) -> str:
    """
    Hash a password using bcrypt.

    Args:
        password: Plain text password to hash

    Returns:
        Hashed password string
    """
    # Generate salt and hash password
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')
