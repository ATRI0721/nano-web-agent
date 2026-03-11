"""Pytest configuration and fixtures for AI module tests."""

import pytest
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, Mock
from types import SimpleNamespace

# Add app directory to path
app_dir = Path(__file__).parent.parent.parent / "app"
sys.path.insert(0, str(app_dir))


@pytest.fixture
def mock_llm():
    """Mock LLM instance."""
    llm = AsyncMock()
    llm.chat = AsyncMock(return_value="Test response")
    llm.chat_stream = AsyncMock()
    llm.model = "gpt-4"
    llm.api_key = "test-key"
    return llm


@pytest.fixture
def mock_redis():
    """Mock Redis client."""
    redis = AsyncMock()
    redis.get = AsyncMock(return_value=None)
    redis.set = AsyncMock(return_value=True)
    redis.delete = AsyncMock(return_value=1)
    redis.exists = AsyncMock(return_value=0)
    redis.keys = AsyncMock(return_value=[])
    return redis


@pytest.fixture
def mock_db_session():
    """Mock database session."""
    session = AsyncMock()
    session.execute = AsyncMock(return_value=Mock(scalars=Mock(all=AsyncMock(return_value=[]))))
    session.add = Mock()
    session.commit = AsyncMock()
    session.rollback = AsyncMock()
    session.refresh = Mock()
    return session


@pytest.fixture
def mock_vector_db():
    """Mock vector database client."""
    vector_db = MagicMock()
    vector_db.search = MagicMock(return_value=[])
    vector_db.add = MagicMock(return_value=True)
    vector_db.delete = MagicMock(return_value=True)
    return vector_db


@pytest.fixture
def temp_path(tmp_path):
    """Temporary path for file operations."""
    return tmp_path


@pytest.fixture
def sample_agent_config():
    """Sample agent configuration."""
    return {
        "name": "test_agent",
        "description": "Test agent description",
        "system_prompt": "You are a test agent",
        "model": "gpt-4",
        "temperature": 0.7,
        "tools": ["weather", "web_search"],
        "skills": ["test_skill"]
    }


@pytest.fixture
def sample_messages():
    """Sample conversation messages."""
    return [
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Hi there!"},
        {"role": "user", "content": "How are you?"}
    ]


@pytest.fixture
def mock_tool_registry():
    """Mock tool registry."""
    registry = MagicMock()
    registry.get_all = MagicMock(return_value=[])
    registry.get = MagicMock(return_value=None)
    registry.execute = AsyncMock(return_value="Tool result")
    return registry


@pytest.fixture
def event_loop_policy():
    """Event loop policy for async tests."""
    import asyncio
    return asyncio.DefaultEventLoopPolicy()
