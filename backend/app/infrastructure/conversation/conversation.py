"""
Conversation history cache with Read-Through strategy.

Enhanced with real-time buffer merge for cross-device visibility.
"""

from redis.asyncio import Redis
import json
from typing import List, Dict, Any

from app.ai.schema import (
    AgentMessage,
    AgentResponse,
    ToolCall,
    ToolResult,
    deserialize_messages,
    db_to_agent_schema,
)
from app.application.interfaces import IConversationCache
from app.core.config import config
from app.core.logger import logger
from app.database.db import get_async_session
from app.database.schema import Conversation


# Cache key prefixes
CONVERSATION_KEY_PREFIX = "conv:"
CONVERSATION_TTL = 3600  # 1 hour


class ConversationCache(IConversationCache):
    def __init__(self):
        self.redis = Redis.from_url(
            config.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
        )

    async def close(self) -> None:
        """Close Redis connection."""
        await self.redis.close()
        logger.debug("ConversationCache Redis connection closed")

    async def __aenter__(self):
        """Async context manager entry."""
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.close()

    async def get_conversation(self, conversation_id: str) -> list[AgentMessage]:

        cache_key = f"{CONVERSATION_KEY_PREFIX}{conversation_id}"

        # Try to get from cache first
        cached_data = await self.redis.get(cache_key)
        if cached_data is not None:
            logger.debug(f"Got conversation from cache: {cache_key}")
            cached_data = json.loads(cached_data)
            return deserialize_messages(cached_data)

        # Load from database
        data = await self._load_conversation_from_db(conversation_id)

        # Save to cache
        await self.save_cache(conversation_id, data)

        return data

    async def append_message(self, conversation_id: str, message: AgentMessage) -> None:
        conversation = await self.get_conversation(conversation_id)
        conversation.append(message)
        await self.save_cache(conversation_id, conversation)

    async def append_tool_call(
        self,
        conversation_id: str,
        tool_call_id: str,
        name: str,
        arguments: Dict[str, Any],
    ) -> None:
        conversation = await self.get_conversation(conversation_id)
        ai_message = conversation[-1]
        assert isinstance(ai_message, AgentResponse)
        tool_call = ToolCall(id=tool_call_id, name=name, arguments=arguments)
        ai_message.tool_calls.append(tool_call)
        await self.save_cache(conversation_id, conversation)

    async def append_tool_result(
        self, conversation_id: str, tool_call_id: str, content: str
    ) -> None:
        conversation = await self.get_conversation(conversation_id)
        assert isinstance(conversation[-1], AgentResponse)
        tool_result = ToolResult(content=content, tool_call_id=tool_call_id)
        conversation.append(tool_result)
        await self.save_cache(conversation_id, conversation)

    async def invalidate(self, conversation_id: str) -> None:
        """
        Invalidate cached conversation.

        Args:
            conversation_id: Conversation ID
        """
        cache_key = f"{CONVERSATION_KEY_PREFIX}{conversation_id}"
        await self.redis.delete(cache_key)
        logger.debug(f"Invalidated cache: {cache_key}")

    async def save_cache(
        self, conversation_id: str, messages: List[AgentMessage]
    ) -> None:
        """
        Save conversation history to cache.

        Args:
            conversation_id: Conversation ID
            messages: Conversation history
        """
        cache_key = f"{CONVERSATION_KEY_PREFIX}{conversation_id}"
        await self.redis.setex(
            cache_key, CONVERSATION_TTL, json.dumps([m.to_dict() for m in messages])
        )
        logger.debug(f"Saved conversation to cache: {cache_key}")

    async def _load_conversation_from_db(
        self, conversation_id: str
    ) -> list[AgentMessage]:
        async with get_async_session() as session:
            conversation = await session.get(Conversation, conversation_id)

            if conversation is None:
                raise ValueError(f"Conversation not found: {conversation_id}")

            history = db_to_agent_schema(conversation.messages)
            return history

conversation_cache = ConversationCache()