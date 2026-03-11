"""Pytest configuration and fixtures for repository tests."""

import pytest
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, Mock, patch
from types import SimpleNamespace

# Add app directory to path
app_dir = Path(__file__).parent.parent.parent.parent / "app"
sys.path.insert(0, str(app_dir))


@pytest.fixture
def mock_redis():
    """Mock Redis client."""
    redis = AsyncMock()
    redis.get = AsyncMock(return_value=None)
    redis.set = AsyncMock(return_value=True)
    redis.setex = AsyncMock(return_value=True)
    redis.delete = AsyncMock(return_value=1)
    redis.exists = AsyncMock(return_value=0)
    redis.keys = AsyncMock(return_value=[])
    return redis


@pytest.fixture
def mock_db_session():
    """Mock database session."""
    session = AsyncMock()
    session.get = AsyncMock(return_value=None)
    session.execute = AsyncMock(return_value=Mock(scalars=Mock(all=AsyncMock(return_value=[]))))
    session.add = Mock()
    session.commit = AsyncMock()
    session.rollback = AsyncMock()
    session.refresh = Mock()
    return session


@pytest.fixture
def mock_conversation():
    """Mock conversation object from database."""
    conv = SimpleNamespace(
        id="test_conv_1",
        title="Test Conversation",
        messages=[]
    )
    return conv


@pytest.fixture
def sample_messages():
    """Sample agent messages for testing."""
    from app.ai.schema import AgentRequest, AgentResponse, ToolCall

    return [
        AgentRequest(role="user", content="Hello, how are you?"),
        AgentResponse(
            role="assistant",
            content="I'm doing well, thank you!",
            tool_calls=[]
        ),
        AgentRequest(role="user", content="What's the weather?")
    ]


@pytest.fixture
def sample_tool_call_message():
    """Sample message with tool calls."""
    from app.ai.schema import AgentResponse, ToolCall

    return AgentResponse(
        role="assistant",
        content="Let me check the weather for you.",
        tool_calls=[
            ToolCall(
                id="call_123",
                name="weather",
                arguments={"location": "Beijing", "unit": "celsius"}
            )
        ]
    )


@pytest.fixture
def serialized_messages():
    """Serialized messages for Redis cache testing."""
    return [
        {"role": "user", "content": "Hello, how are you?"},
        {"role": "assistant", "content": "I'm doing well, thank you!"},
        {"role": "user", "content": "What's the weather?"}
    ]


@pytest.fixture
def sample_agent_config():
    """Sample agent configuration."""
    return {
        "name": "test_agent",
        "description": "Test agent for unit testing",
        "system_prompt": "You are a helpful test agent",
        "model": "gpt-4",
        "temperature": 0.7,
        "max_tokens": 2000,
        "tools": ["weather", "web_search"],
        "skills": ["conversation", "analysis"]
    }


@pytest.fixture
def sample_context_builder_config():
    """Sample context builder configuration."""
    return {
        "name": "test_builder",
        "description": "Test context builder",
        "providers": ["history", "memory"],
        "max_tokens": 4000,
        "system_prompt": "You are a helpful assistant"
    }


@pytest.fixture
def temp_data_dir(tmp_path):
    """Temporary data directory for file system tests."""
    data_dir = tmp_path / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir


@pytest.fixture
def mock_config(temp_data_dir):
    """Mock configuration with temporary data directory."""
    config = SimpleNamespace(
        DATA_DIR=temp_data_dir,
        REDIS_URL="redis://localhost:6379/0"
    )
    return config
