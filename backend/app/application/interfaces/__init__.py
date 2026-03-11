"""
Application Layer Interfaces

应用层接口定义 - 定义基础设施层的抽象接口
"""

from .cache import ICache
from .chunk_buffer import IAIChunkBuffer
from .conversation_storage import IConversationCache, IConversationStorage
from .distributed_lock import IDistributedLock
from .event_bus import IEventBus
from .file_storage import IFileStorage, FileMetadata
from .vector_db import IVectorDatabase, Document, SearchResult

__all__ = [
    "IAIChunkBuffer",
    "IConversationCache",
    "IConversationStorage",
    "ICache",
    "IDistributedLock",
    "IEventBus",
    "IFileStorage",
    "FileMetadata",
    "IVectorDatabase",
    "Document",
    "SearchResult",
]
