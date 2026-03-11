"""Unit tests for history.py repository module.

Tests cover:
- Redis caching logic
- Database fallback logic
- Cache invalidation on error
- JSON serialization/deserialization
- Error handling
"""

import json
import pytest
from unittest.mock import AsyncMock, MagicMock, Mock, patch
from redis.exceptions import RedisError

from app.ai.repository.history import (
    RedisHistoryRepository,
    DBHistoryRepository,
    CONVERSATION_KEY_PREFIX,
    CONVERSATION_TTL
)
from app.ai.schema import AgentRequest, AgentResponse, ToolCall, ToolResult


class TestRedisHistoryRepository:
    """Test suite for RedisHistoryRepository."""

    @pytest.fixture
    def repository(self, mock_redis):
        """Create a RedisHistoryRepository with mocked Redis."""
        repo = RedisHistoryRepository()
        repo.redis = mock_redis
        # Mock the DB repository as well
        repo._db_repo = AsyncMock()
        repo._db_repo.get_history = AsyncMock(return_value=[])
        return repo

    @pytest.mark.asyncio
    async def test_get_history_from_cache(self, repository, sample_messages, serialized_messages):
        """Test retrieving history from Redis cache."""
        conversation_id = "test_conv_123"
        cached_data = json.dumps([msg.to_dict() for msg in sample_messages])

        repository.redis.get = AsyncMock(return_value=cached_data)

        result = await repository.get_history(conversation_id)

        assert len(result) == 3
        assert result[0].role == "user"
        assert result[0].content == "Hello, how are you?"
        assert result[1].role == "assistant"
        repository.redis.get.assert_called_once_with(f"{CONVERSATION_KEY_PREFIX}{conversation_id}")
        # Should not call DB repository when cache hits
        repository._db_repo.get_history.assert_not_called()

    @pytest.mark.asyncio
    async def test_get_history_cache_miss_falls_back_to_db(self, repository, sample_messages):
        """Test fallback to database when cache miss occurs."""
        conversation_id = "test_conv_123"

        # Cache miss
        repository.redis.get = AsyncMock(return_value=None)
        # DB returns data
        repository._db_repo.get_history = AsyncMock(return_value=sample_messages)

        result = await repository.get_history(conversation_id)

        assert len(result) == 3
        repository._db_repo.get_history.assert_called_once_with(conversation_id)

    @pytest.mark.asyncio
    async def test_get_history_caches_db_result(self, repository, sample_messages):
        """Test that DB results are cached in Redis."""
        conversation_id = "test_conv_123"

        repository.redis.get = AsyncMock(return_value=None)
        repository._db_repo.get_history = AsyncMock(return_value=sample_messages)

        await repository.get_history(conversation_id)

        # Verify cache was set
        expected_cache_data = json.dumps([msg.to_dict() for msg in sample_messages])
        repository.redis.setex.assert_called_once_with(
            f"{CONVERSATION_KEY_PREFIX}{conversation_id}",
            CONVERSATION_TTL,
            expected_cache_data
        )

    @pytest.mark.asyncio
    async def test_get_history_handles_corrupted_cache(self, repository, sample_messages):
        """Test handling of corrupted JSON cache data."""
        conversation_id = "test_conv_123"

        # Return corrupted JSON
        repository.redis.get = AsyncMock(return_value="invalid json{{{")
        repository.redis.delete = AsyncMock(return_value=1)
        repository._db_repo.get_history = AsyncMock(return_value=sample_messages)

        result = await repository.get_history(conversation_id)

        # Should fall back to DB
        assert len(result) == 3
        repository._db_repo.get_history.assert_called_once()
        # Should delete corrupted cache
        repository.redis.delete.assert_called_once_with(f"{CONVERSATION_KEY_PREFIX}{conversation_id}")

    @pytest.mark.asyncio
    async def test_get_history_handles_redis_error(self, repository, sample_messages):
        """Test handling of Redis connection errors."""
        conversation_id = "test_conv_123"

        # Redis connection error
        repository.redis.get = AsyncMock(side_effect=RedisError("Connection lost"))
        repository._db_repo.get_history = AsyncMock(return_value=sample_messages)

        result = await repository.get_history(conversation_id)

        # Should fall back to DB despite Redis error
        assert len(result) == 3
        repository._db_repo.get_history.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_history_handles_cache_delete_error(self, repository, sample_messages):
        """Test handling when deleting corrupted cache fails."""
        conversation_id = "test_conv_123"

        repository.redis.get = AsyncMock(return_value="invalid json{{{")
        repository.redis.delete = AsyncMock(side_effect=RedisError("Delete failed"))
        repository._db_repo.get_history = AsyncMock(return_value=sample_messages)

        # Should not raise, should continue to DB
        result = await repository.get_history(conversation_id)
        assert len(result) == 3

    @pytest.mark.asyncio
    async def test_get_history_handles_cache_write_error(self, repository, sample_messages):
        """Test handling when writing to cache fails."""
        conversation_id = "test_conv_123"

        repository.redis.get = AsyncMock(return_value=None)
        repository.redis.setex = AsyncMock(side_effect=RedisError("Write failed"))
        repository._db_repo.get_history = AsyncMock(return_value=sample_messages)

        # Should return DB result despite cache write failure
        result = await repository.get_history(conversation_id)
        assert len(result) == 3

    @pytest.mark.asyncio
    async def test_get_history_with_tool_calls(self, repository, sample_tool_call_message):
        """Test retrieving messages with tool calls from cache."""
        conversation_id = "test_conv_456"
        messages = [
            AgentRequest(role="user", content="Check weather in Beijing"),
            sample_tool_call_message
        ]
        cached_data = json.dumps([msg.to_dict() for msg in messages])

        repository.redis.get = AsyncMock(return_value=cached_data)

        result = await repository.get_history(conversation_id)

        assert len(result) == 2
        assert result[1].role == "assistant"
        assert len(result[1].tool_calls) == 1
        assert result[1].tool_calls[0].name == "weather"
        assert result[1].tool_calls[0].arguments["location"] == "Beijing"

    @pytest.mark.asyncio
    async def test_get_history_with_tool_results(self, repository):
        """Test retrieving messages with tool results from cache."""
        conversation_id = "test_conv_789"
        messages = [
            AgentRequest(role="user", content="Check weather"),
            AgentResponse(
                role="assistant",
                content="I'll check that.",
                tool_calls=[ToolCall(id="call_1", name="weather", arguments={"city": "Tokyo"})]
            ),
            ToolResult(role="tool", content="Sunny, 25°C", tool_call_id="call_1")
        ]
        cached_data = json.dumps([msg.to_dict() for msg in messages])

        repository.redis.get = AsyncMock(return_value=cached_data)

        result = await repository.get_history(conversation_id)

        assert len(result) == 3
        assert result[2].role == "tool"
        assert result[2].tool_call_id == "call_1"
        assert result[2].content == "Sunny, 25°C"

    @pytest.mark.asyncio
    async def test_get_history_empty_conversation_id_raises_error(self, repository):
        """Test that empty conversation_id raises ValueError."""
        with pytest.raises(ValueError, match="Conversation ID required"):
            await repository.get_history("")

        with pytest.raises(ValueError, match="Conversation ID required"):
            await repository.get_history(None)

    @pytest.mark.asyncio
    async def test_get_history_database_error_propagates(self, repository):
        """Test that database errors are propagated."""
        conversation_id = "test_conv_999"

        repository.redis.get = AsyncMock(return_value=None)
        repository._db_repo.get_history = AsyncMock(side_effect=Exception("DB connection failed"))

        with pytest.raises(Exception, match="DB connection failed"):
            await repository.get_history(conversation_id)

    @pytest.mark.asyncio
    async def test_get_history_serialization_error_in_cache_write(self, repository, sample_messages):
        """Test handling of serialization errors when caching."""
        conversation_id = "test_conv_111"

        repository.redis.get = AsyncMock(return_value=None)
        repository._db_repo.get_history = AsyncMock(return_value=sample_messages)

        # Mock an object that can't be serialized
        class UnserializableObject:
            pass

        bad_messages = [AgentRequest(role="user", content=UnserializableObject())]
        repository._db_repo.get_history = AsyncMock(return_value=bad_messages)

        # Should handle the error gracefully
        result = await repository.get_history(conversation_id)
        # Even if caching fails, should return the data
        assert len(result) == 1


class TestDBHistoryRepository:
    """Test suite for DBHistoryRepository."""

    @pytest.fixture
    def repository(self, mock_db_session):
        """Create a DBHistoryRepository with mocked database."""
        repo = DBHistoryRepository()

        # We need to patch get_async_session to return our mock
        async def mock_session_gen():
            yield mock_db_session

        with patch('app.ai.repository.history.get_async_session', mock_session_gen):
            yield repo

    @pytest.mark.asyncio
    async def test_get_history_success(self, repository, mock_db_session, mock_conversation, sample_messages):
        """Test successful retrieval from database."""
        conversation_id = "test_conv_123"

        # Mock the database response
        mock_conversation.messages = []
        mock_db_session.get = AsyncMock(return_value=mock_conversation)

        with patch('app.ai.repository.history.db_to_agent_schema', return_value=sample_messages):
            result = await repository.get_history(conversation_id)

        assert len(result) == 3
        mock_db_session.get.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_history_conversation_not_found(self, repository, mock_db_session):
        """Test handling of non-existent conversation."""
        conversation_id = "nonexistent_conv"

        mock_db_session.get = AsyncMock(return_value=None)

        with pytest.raises(ValueError, match=f"Conversation not found: {conversation_id}"):
            await repository.get_history(conversation_id)

    @pytest.mark.asyncio
    async def test_get_history_empty_conversation_id(self, repository):
        """Test that empty conversation_id raises ValueError."""
        with pytest.raises(ValueError, match="Conversation ID required"):
            await repository.get_history("")

        with pytest.raises(ValueError, match="Conversation ID required"):
            await repository.get_history(None)

    @pytest.mark.asyncio
    async def test_get_history_database_error(self, repository):
        """Test handling of database connection errors."""
        conversation_id = "test_conv_999"

        async def mock_session_gen():
            raise Exception("Database connection failed")

        with patch('app.ai.repository.history.get_async_session', mock_session_gen):
            with pytest.raises(Exception, match="Database connection failed"):
                await repository.get_history(conversation_id)


class TestIntegration:
    """Integration tests for history repository components."""

    @pytest.mark.asyncio
    async def test_cache_and_db_interplay(self):
        """Test the interaction between cache and database."""
        # Create a real instance with mocked dependencies
        repo = RedisHistoryRepository()

        # Mock both Redis and DB
        repo.redis = AsyncMock()
        repo._db_repo = AsyncMock()

        conversation_id = "test_conv_integration"

        # Scenario 1: Cache miss, DB hit, then cache
        repo.redis.get = AsyncMock(return_value=None)
        sample_data = [AgentRequest(role="user", content="Test")]
        repo._db_repo.get_history = AsyncMock(return_value=sample_data)

        result = await repo.get_history(conversation_id)

        assert len(result) == 1
        repo._db_repo.get_history.assert_called_once()
        repo.redis.setex.assert_called_once()

        # Scenario 2: Cache hit on subsequent call
        cached_data = json.dumps([msg.to_dict() for msg in sample_data])
        repo.redis.get = AsyncMock(return_value=cached_data)

        result = await repo.get_history(conversation_id)

        assert len(result) == 1
        # DB should not be called on cache hit
        assert repo._db_repo.get_history.call_count == 1  # Still 1 from first call
