"""
In-memory implementation of AI chunk buffer.
Temporarily stores streaming AI text chunks before persistence.

Note: This implementation uses process-local storage.
Data will be lost if the process restarts.
Not suitable for multi-process deployments.
"""

import asyncio
from typing import Dict, List, Optional
from app.core.logger import logger
from app.application.interfaces import IAIChunkBuffer


# In-memory storage: {ai_msg_id: [chunks]}
_chunks_store: Dict[str, List[str]] = {}
# TTL tracking: {ai_msg_id: expiration_time}
_chunks_ttl: Dict[str, float] = {}
# Lock for thread-safe operations
_lock = asyncio.Lock()

# Default TTL in seconds
AI_CHUNKS_TTL = 1800  # 30 minutes - temporary storage


class MemoryAIChunkBuffer(IAIChunkBuffer):
    """
    AI output chunk buffer using in-memory storage.

    Responsibilities:
    - Append streaming AI text chunks to memory buffer
    - Retrieve accumulated chunks for real-time visibility
    - Retrieve and clear accumulated chunks when ready for persistence
    - Automatically cleanup expired entries

    Note: This implementation is process-local. Data is lost on process restart.
    Use RedisAIChunkBuffer for distributed systems.
    """

    def __init__(self, ttl: int = AI_CHUNKS_TTL, auto_cleanup: bool = True):
        """
        Initialize the memory chunk buffer.

        Args:
            ttl: Time-to-live for chunks in seconds (default: 1800)
            auto_cleanup: Whether to automatically cleanup expired entries (default: True)
        """
        self.ttl = ttl
        self.auto_cleanup = auto_cleanup
        self._cleanup_task: Optional[asyncio.Task] = None

        if auto_cleanup:
            self._cleanup_task = asyncio.create_task(self._cleanup_expired())

    async def append_ai_chunk(self, ai_msg_id: str, content: str) -> None:
        """
        Append a text chunk to the AI message buffer.

        Args:
            ai_msg_id: AI message ID (database message ID)
            content: Text chunk content
        """
        if not content:
            return

        async with _lock:
            if ai_msg_id not in _chunks_store:
                _chunks_store[ai_msg_id] = []

            _chunks_store[ai_msg_id].append(content)
            # Update TTL
            _chunks_ttl[ai_msg_id] = asyncio.get_event_loop().time() + self.ttl

        buffer_size = len(_chunks_store[ai_msg_id])
        logger.debug(
            f"Appended AI chunk: ai_msg_id={ai_msg_id}, "
            f"chunk_length={len(content)}, buffer_size={buffer_size}"
        )

    async def get_and_clear_ai_chunks(self, ai_msg_id: str) -> str:
        """
        Get all accumulated chunks and clear the buffer.

        Args:
            ai_msg_id: AI message ID

        Returns:
            Concatenated content from all chunks
        """
        async with _lock:
            chunks = _chunks_store.pop(ai_msg_id, [])
            _chunks_ttl.pop(ai_msg_id, None)

        if not chunks:
            logger.debug(f"No chunks found for ai_msg_id={ai_msg_id}")
            return ""

        # Concatenate all chunks
        full_content = "".join(chunks)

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
        async with _lock:
            return ai_msg_id in _chunks_store and len(_chunks_store[ai_msg_id]) > 0

    async def get_chunks_without_clear(self, ai_msg_id: str) -> str:
        """
        Get accumulated chunks without clearing the buffer.

        Used by API layer for real-time visibility of in-progress messages.

        Args:
            ai_msg_id: AI message ID

        Returns:
            Concatenated content from all chunks
        """
        async with _lock:
            chunks = _chunks_store.get(ai_msg_id, [])

        if not chunks:
            return ""

        # Concatenate all chunks
        full_content = "".join(chunks)

        logger.debug(
            f"Retrieved AI chunks (without clear): ai_msg_id={ai_msg_id}, "
            f"total_length={len(full_content)}, chunk_count={len(chunks)}"
        )

        return full_content

    async def _cleanup_expired(self) -> None:
        """
        Background task to cleanup expired chunks.
        Runs every 60 seconds.
        """
        while True:
            try:
                await asyncio.sleep(60)
                current_time = asyncio.get_event_loop().time()

                async with _lock:
                    expired_ids = [
                        msg_id
                        for msg_id, expiry in _chunks_ttl.items()
                        if expiry < current_time
                    ]

                    for msg_id in expired_ids:
                        _chunks_store.pop(msg_id, None)
                        _chunks_ttl.pop(msg_id, None)

                if expired_ids:
                    logger.debug(
                        f"Cleaned up {len(expired_ids)} expired chunk buffers"
                    )
            except asyncio.CancelledError:
                logger.info("Memory chunk buffer cleanup task cancelled")
                break
            except Exception as e:
                logger.error(f"Error in memory chunk buffer cleanup: {e}")

    async def close(self) -> None:
        """
        Stop the cleanup task and clear all stored chunks.
        """
        if self._cleanup_task:
            self._cleanup_task.cancel()
            try:
                await self._cleanup_task
            except asyncio.CancelledError:
                pass

        async with _lock:
            _chunks_store.clear()
            _chunks_ttl.clear()

        logger.info("Memory chunk buffer closed and cleared")
