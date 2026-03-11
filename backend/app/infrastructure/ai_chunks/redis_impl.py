"""
Redis implementation of AI chunk buffer using Redis List structure.
Temporarily stores streaming AI text chunks before persistence.

Design:
- Single buffer per message (ai_chunks:{ai_msg_id})
- Provides real-time visibility via status="pending" lookup
"""

from redis.asyncio import Redis
from app.core.config import config
from app.core.logger import logger
from app.application.interfaces import IAIChunkBuffer


# Cache key prefix
AI_CHUNKS_KEY_PREFIX = "ai_chunks:"
AI_CHUNKS_TTL = 1800  # 30 minutes - temporary storage


# Lua script for atomic chunk append
# This ensures that even under high concurrency, chunks are appended in order
APPEND_CHUNK_LUA = """
local buffer_key = KEYS[1]
local content = ARGV[1]
local ttl = ARGV[2]

-- Append chunk to end of list
redis.call("RPUSH", buffer_key, content)

-- Set TTL on first push or refresh it
redis.call("EXPIRE", buffer_key, ttl)

-- Return new length of the buffer
return redis.call("LLEN", buffer_key)
"""


class RedisAIChunkBuffer(IAIChunkBuffer):
    """
    AI output chunk buffer using Redis List with atomic operations.

    Responsibilities:
    - Append streaming AI text chunks to Redis List (atomically via Lua)
    - Retrieve accumulated chunks for real-time visibility
    - Retrieve and clear accumulated chunks when ready for persistence
    """

    def __init__(self, redis_url: str | None = None):
        """
        Initialize the Redis chunk buffer.

        Args:
            redis_url: Redis connection URL. If not provided, uses config.REDIS_URL
        """
        self.redis_url = redis_url or config.REDIS_URL
        self.redis = Redis.from_url(
            self.redis_url,
            encoding="utf-8",
            decode_responses=True,
        )

    async def append_ai_chunk(self, ai_msg_id: str, content: str) -> None:
        """
        Append a text chunk to the AI message buffer using atomic Lua script.

        Args:
            ai_msg_id: AI message ID (database message ID)
            content: Text chunk content
        """
        if not content:
            return

        buffer_key = f"{AI_CHUNKS_KEY_PREFIX}{ai_msg_id}"

        # Use Lua script for atomic append (prevents race conditions)
        result = await self.redis.eval(
            APPEND_CHUNK_LUA,
            1,
            buffer_key,
            content,
            AI_CHUNKS_TTL,
        )

        logger.debug(
            f"Appended AI chunk: ai_msg_id={ai_msg_id}, "
            f"chunk_length={len(content)}, buffer_size={result}"
        )

    async def get_and_clear_ai_chunks(self, ai_msg_id: str) -> str:
        """
        Get all accumulated chunks and clear the buffer.

        Args:
            ai_msg_id: AI message ID

        Returns:
            Concatenated content from all chunks
        """
        buffer_key = f"{AI_CHUNKS_KEY_PREFIX}{ai_msg_id}"

        # Get all elements from list (LRANGE with 0, -1 gets all)
        chunks = await self.redis.lrange(buffer_key, 0, -1)

        if not chunks:
            logger.debug(f"No chunks found for ai_msg_id={ai_msg_id}")
            return ""

        # Concatenate all chunks
        full_content = "".join(chunks)

        # Delete the buffer key
        await self.redis.delete(buffer_key)

        logger.info(
            f"Retrieved and cleared AI chunks: ai_msg_id={ai_msg_id}, "
            f"total_length={len(full_content)}, chunk_count={len(chunks)}"
        )

        return full_content

    async def has_chunks(self, ai_msg_id: str) -> bool:
        """
        Check if there are buffered chunks for an AI message.

        Args:
            ai_msg_id: AI message ID

        Returns:
            True if chunks exist, False otherwise
        """
        buffer_key = f"{AI_CHUNKS_KEY_PREFIX}{ai_msg_id}"
        count = await self.redis.llen(buffer_key)
        return count > 0

    async def get_chunks_without_clear(self, ai_msg_id: str) -> str:
        """
        Get accumulated chunks without clearing the buffer.

        Used by API layer for real-time visibility of in-progress messages.

        Args:
            ai_msg_id: AI message ID

        Returns:
            Concatenated content from all chunks
        """
        buffer_key = f"{AI_CHUNKS_KEY_PREFIX}{ai_msg_id}"

        # Get all elements from list (LRANGE with 0, -1 gets all)
        chunks = await self.redis.lrange(buffer_key, 0, -1)

        if not chunks:
            return ""

        # Concatenate all chunks
        full_content = "".join(chunks)

        logger.debug(
            f"Retrieved AI chunks (without clear): ai_msg_id={ai_msg_id}, "
            f"total_length={len(full_content)}, chunk_count={len(chunks)}"
        )

        return full_content

    async def close(self) -> None:
        """
        Close the Redis connection.
        """
        await self.redis.close()
