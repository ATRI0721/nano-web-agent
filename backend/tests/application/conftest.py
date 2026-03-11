"""
Shared fixtures for application layer tests
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, Mock


@pytest.fixture
def event_loop():
    """创建事件循环"""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def async_mock():
    """创建异步Mock对象"""
    return AsyncMock()


@pytest.fixture
def mock_logger():
    """Mock日志记录器"""
    logger = Mock()
    logger.info = Mock()
    logger.warning = Mock()
    logger.error = Mock()
    logger.debug = Mock()
    logger.exception = Mock()
    return logger
