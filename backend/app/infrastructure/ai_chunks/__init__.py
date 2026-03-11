"""
AI Chunk Buffer Module

Provides a pluggable interface for temporarily storing streaming AI text chunks
before persistence. Supports multiple backend implementations (Redis, memory, etc.).
"""

from .redis_impl import RedisAIChunkBuffer
from .memory_impl import MemoryAIChunkBuffer

__all__ = ["RedisAIChunkBuffer", "MemoryAIChunkBuffer"]
