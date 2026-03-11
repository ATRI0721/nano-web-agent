"""
Utility functions for common operations.

Provides helpers for UUID generation, timestamps, verification codes,
and unique service naming.
"""

from datetime import datetime, timezone
import socket
import uuid
import random

from app.core.logger import logger


def generate_uuid() -> str:
    """
    Generate a random UUID v4 string.

    Returns:
        UUID as a string
    """
    return str(uuid.uuid4())


def get_time() -> datetime:
    """
    Get the current UTC datetime.

    Returns:
        Current datetime in UTC timezone
    """
    return datetime.now(timezone.utc)


def generate_code(length: int = 6) -> str:
    """
    Generate a numeric verification code.

    Args:
        length: Number of digits for the code (default: 6)

    Returns:
        Numeric code as string
    """
    return "".join(str(random.randint(0, 9)) for _ in range(length))

def generate_unique_consumer_name(service_name: str) -> str:
    """
    Generate a unique consumer name for distributed deployment.

    Combines service name with hostname and UUID to ensure uniqueness
    across multiple instances/containers.

    Args:
        service_name: Base service name (e.g., "agent_service", "db_service")

    Returns:
        Unique consumer name in format: service_name@hostname_uuid_short

    Examples:
        agent_service@host-01_a3f2b1
        db_service@pod-5_7c9d2e
    """
    try:
        hostname = socket.gethostname()
    except Exception:
        hostname = "unknown"

    # Generate short UUID (first 8 chars)
    unique_id = str(uuid.uuid4())[:8]

    consumer_name = f"{service_name}@{hostname}_{unique_id}"

    logger.debug(f"Generated unique consumer name: {consumer_name}")

    return consumer_name

