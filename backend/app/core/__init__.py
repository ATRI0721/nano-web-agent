"""
Core module - provides core functionality for the application.

Exports:
- container: DI container for dependency injection
- config: Application configuration
- logger: Application logger
"""

from app.core.container import container
from app.core.config import config
from app.core.logger import logger

__all__ = ["container", "config", "logger"]
