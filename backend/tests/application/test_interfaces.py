"""
测试模块：app\application\interfaces
提供所有接口的单元测试，包括mock实现和测试用例
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, MagicMock, patch
from datetime import datetime
from typing import List, Dict, Any, Optional

from app.application.interfaces.cache import ICache
from app.application.interfaces.chunk_buffer import IAIChunkBuffer
from app.application.interfaces.conversation_storage import IConversationCache, IConversationStorage
from app.application.interfaces.distributed_lock import IDistributedLock
from app.application.interfaces.event_bus import IEventBus, Consumer, StreamMessage
from app.application.interfaces.file_storage import IFileStorage, FileMetadata
from app.application.interfaces.vector_db import IVectorDatabase, Document, SearchResult
from app.ai.schema import AgentMessage, ToolCall
from app.application.schema.message import BaseMessage, UserInputMessage


# =============================================================================
# Mock Implementations
# =============================================================================

class MockCache(ICache):
    """ICache接口的mock实现"""

    def __init__(self):
        self._storage: Dict[str, str] = {}
        self._lists: Dict[str, List[str]] = {}

    async def get(self, key: str) -> Optional[str]:
        return self._storage.get(key)

    async def set(self, key: str, value: str, ex: Optional[int] = None) -> None:
        self._storage[key] = value
        # 在真实实现中，ex会设置过期时间，这里简化处理

    async def delete(self, key: str) -> None:
        if key in self._storage:
            del self._storage[key]

    async def exists(self, key: str) -> bool:
        return key in self._storage

    async def expire(self, key: str, seconds: int) -> None:
        # mock实现中简化处理
        pass

    async def rpush(self, key: str, value: str) -> None:
        if key not in self._lists:
            self._lists[key] = []
        self._lists[key].append(value)

    async def llen(self, key: str) -> int:
        return len(self._lists.get(key, []))

    async def lindex(self, key: str, index: int) -> Optional[str]:
        lst = self._lists.get(key, [])
        if 0 <= index < len(lst):
            return lst[index]
        return None


class MockAIChunkBuffer(IAIChunkBuffer):
    """IAIChunkBuffer接口的mock实现"""

    def __init__(self):
        self._buffers: Dict[str, List[str]] = {}

    async def append_ai_chunk(self, ai_msg_id: str, content: str) -> None:
        if ai_msg_id not in self._buffers:
            self._buffers[ai_msg_id] = []
        self._buffers[ai_msg_id].append(content)

    async def get_and_clear_ai_chunks(self, ai_msg_id: str) -> str:
        if ai_msg_id in self._buffers:
            chunks = self._buffers[ai_msg_id]
            self._buffers[ai_msg_id] = []
            return "".join(chunks)
        return ""

    async def has_chunks(self, ai_msg_id: str) -> bool:
        return ai_msg_id in self._buffers and len(self._buffers[ai_msg_id]) > 0

    async def get_chunks_without_clear(self, ai_msg_id: str) -> str:
        if ai_msg_id in self._buffers:
            return "".join(self._buffers[ai_msg_id])
        return ""


class MockConversationCache(IConversationCache):
    """IConversationCache接口的mock实现"""

    def __init__(self):
        self._storage: Dict[str, List[AgentMessage]] = {}

    async def get_conversation(self, conversation_id: str) -> List[AgentMessage]:
        return self._storage.get(conversation_id, [])

    async def append_message(self, conversation_id: str, message: AgentMessage) -> None:
        if conversation_id not in self._storage:
            self._storage[conversation_id] = []
        self._storage[conversation_id].append(message)

    async def append_tool_call(
        self,
        conversation_id: str,
        tool_call_id: str,
        name: str,
        arguments: Dict[str, Any],
    ) -> None:
        # 在mock实现中简化处理
        pass

    async def append_tool_result(
        self, conversation_id: str, tool_call_id: str, content: str
    ) -> None:
        # 在mock实现中简化处理
        pass

    async def invalidate(self, conversation_id: str) -> None:
        if conversation_id in self._storage:
            del self._storage[conversation_id]


class MockConversationStorage(IConversationStorage):
    """IConversationStorage接口的mock实现"""

    def __init__(self):
        self.started = False

    async def start(self) -> None:
        self.started = True

    async def get_conversation(self, conversation_id: str) -> List[AgentMessage]:
        return []

    async def save_message(
        self,
        conversation_id: str,
        message_id: str,
        role: str,
        content: str,
        message_type: Optional[str] = None,
        status: str = "success",
    ) -> None:
        pass

    async def invalidate_cache(self, conversation_id: str) -> None:
        pass


class MockDistributedLock(IDistributedLock):
    """IDistributedLock接口的mock实现"""

    def __init__(self):
        self._locks: Dict[str, Dict] = {}

    async def acquire(
        self,
        conversation_id: str,
        timeout: Optional[float] = None,
        ttl: Optional[int] = None,
    ) -> bool:
        if conversation_id in self._locks:
            return False
        self._locks[conversation_id] = {
            "timeout": timeout,
            "ttl": ttl,
            "acquired_at": datetime.now()
        }
        return True

    async def release(self, conversation_id: str) -> bool:
        if conversation_id in self._locks:
            del self._locks[conversation_id]
            return True
        return False

    async def release_all(self) -> int:
        count = len(self._locks)
        self._locks.clear()
        return count

    def is_locked(self, conversation_id: str) -> bool:
        return conversation_id in self._locks

    def get_active_locks(self) -> Dict[str, Dict]:
        return self._locks.copy()

    def get_active_lock_count(self) -> int:
        return len(self._locks)


class MockEventBus(IEventBus):
    """IEventBus接口的mock实现"""

    def __init__(self):
        self._topics: Dict[str, List[StreamMessage]] = {}
        self._consumers: Dict[str, Consumer] = {}
        self._acked: List[tuple] = []

    async def send(self, topic: str, message: BaseMessage) -> str:
        if topic not in self._topics:
            self._topics[topic] = []
        stream_msg = StreamMessage(
            id=f"msg_{len(self._topics[topic])}",
            topic=topic,
            message=message
        )
        self._topics[topic].append(stream_msg)
        return stream_msg.id

    async def read(
        self,
        topic: str,
        consumer: str,
        count: int = 1,
        block: int = 1000,
    ) -> List[StreamMessage]:
        messages = self._topics.get(topic, [])
        return messages[:count]

    async def ack(
        self,
        topic: str,
        consumer: str,
        message_id: str,
    ) -> None:
        self._acked.append((topic, consumer, message_id))

    def create_consumer(self, topic: str, name: str) -> Consumer:
        consumer = Consumer(self, topic, name)
        self._consumers[name] = consumer
        return consumer

    async def clear_topic(self, topic: str) -> None:
        if topic in self._topics:
            self._topics[topic].clear()


class MockFileStorage(IFileStorage):
    """IFileStorage接口的mock实现"""

    def __init__(self):
        self._files: Dict[str, tuple[bytes, FileMetadata]] = {}
        self._counter = 0

    async def save_file(
        self,
        user_email: str,
        filename: str,
        file_content: bytes,
        content_type: str,
    ) -> FileMetadata:
        self._counter += 1
        file_id = f"file_{self._counter}"
        metadata = FileMetadata(
            file_id=file_id,
            filename=filename,
            file_path=f"/files/{user_email}/{filename}",
            file_size=len(file_content),
            content_type=content_type,
            user_email=user_email,
            upload_time=datetime.now()
        )
        self._files[file_id] = (file_content, metadata)
        return metadata

    async def get_file(self, file_id: str, user_email: str) -> Optional[tuple[bytes, FileMetadata]]:
        if file_id in self._files:
            content, metadata = self._files[file_id]
            if metadata.user_email == user_email:
                return (content, metadata)
        return None

    async def delete_file(self, file_id: str, user_email: str) -> bool:
        if file_id in self._files:
            _, metadata = self._files[file_id]
            if metadata.user_email == user_email:
                del self._files[file_id]
                return True
        return False

    async def list_files(self, user_email: str) -> List[FileMetadata]:
        return [
            metadata for _, metadata in self._files.values()
            if metadata.user_email == user_email
        ]

    async def get_file_metadata(self, file_id: str, user_email: str) -> Optional[FileMetadata]:
        if file_id in self._files:
            _, metadata = self._files[file_id]
            if metadata.user_email == user_email:
                return metadata
        return None


class MockVectorDatabase(IVectorDatabase):
    """IVectorDatabase接口的mock实现"""

    def __init__(self):
        self._collections: Dict[str, Dict[str, Document]] = {}

    async def create_collection(self, user_email: str, collection_name: str) -> bool:
        key = f"{user_email}:{collection_name}"
        if key in self._collections:
            return False
        self._collections[key] = {}
        return True

    async def delete_collection(self, user_email: str, collection_name: str) -> bool:
        key = f"{user_email}:{collection_name}"
        if key in self._collections:
            del self._collections[key]
            return True
        return False

    async def list_collections(self, user_email: str) -> List[str]:
        collections = []
        prefix = f"{user_email}:"
        for key in self._collections.keys():
            if key.startswith(prefix):
                collections.append(key[len(prefix):])
        return collections

    async def collection_exists(self, user_email: str, collection_name: str) -> bool:
        key = f"{user_email}:{collection_name}"
        return key in self._collections

    async def add_documents(
        self,
        user_email: str,
        collection_name: str,
        documents: List[Document],
    ) -> List[str]:
        key = f"{user_email}:{collection_name}"
        if key not in self._collections:
            return []
        ids = []
        for doc in documents:
            self._collections[key][doc.id] = doc
            ids.append(doc.id)
        return ids

    async def delete_documents(
        self,
        user_email: str,
        collection_name: str,
        document_ids: List[str],
    ) -> int:
        key = f"{user_email}:{collection_name}"
        if key not in self._collections:
            return 0
        count = 0
        for doc_id in document_ids:
            if doc_id in self._collections[key]:
                del self._collections[key][doc_id]
                count += 1
        return count

    async def search(
        self,
        user_email: str,
        collection_name: str,
        query: str,
        n_results: int = 10,
        where: Optional[Dict[str, Any]] = None,
    ) -> List[SearchResult]:
        key = f"{user_email}:{collection_name}"
        if key not in self._collections:
            return []
        # 简化的搜索实现，返回所有文档
        results = []
        for doc in self._collections[key].values():
            results.append(SearchResult(
                id=doc.id,
                text=doc.text,
                metadata=doc.metadata,
                score=0.9  # mock score
            ))
            if len(results) >= n_results:
                break
        return results

    async def get_document(
        self,
        user_email: str,
        collection_name: str,
        document_id: str,
    ) -> Optional[Document]:
        key = f"{user_email}:{collection_name}"
        if key in self._collections:
            return self._collections[key].get(document_id)
        return None

    async def count_documents(
        self,
        user_email: str,
        collection_name: str,
    ) -> int:
        key = f"{user_email}:{collection_name}"
        if key in self._collections:
            return len(self._collections[key])
        return 0


# =============================================================================
# Test Fixtures
# =============================================================================

@pytest.fixture
def mock_cache():
    """提供MockCache实例"""
    return MockCache()


@pytest.fixture
def mock_chunk_buffer():
    """提供MockAIChunkBuffer实例"""
    return MockAIChunkBuffer()


@pytest.fixture
def mock_conversation_cache():
    """提供MockConversationCache实例"""
    return MockConversationCache()


@pytest.fixture
def mock_conversation_storage():
    """提供MockConversationStorage实例"""
    return MockConversationStorage()


@pytest.fixture
def mock_distributed_lock():
    """提供MockDistributedLock实例"""
    return MockDistributedLock()


@pytest.fixture
def mock_event_bus():
    """提供MockEventBus实例"""
    return MockEventBus()


@pytest.fixture
def mock_file_storage():
    """提供MockFileStorage实例"""
    return MockFileStorage()


@pytest.fixture
def mock_vector_db():
    """提供MockVectorDatabase实例"""
    return MockVectorDatabase()


@pytest.fixture
def sample_message():
    """提供示例AgentMessage"""
    return AgentMessage(role="user", content="Hello, world!")


@pytest.fixture
def sample_base_message():
    """提供示例BaseMessage"""
    return UserInputMessage(
        request_id="req_123",
        conversation_id="conv_456",
        content="Test content"
    )


# =============================================================================
# ICache Tests
# =============================================================================

class TestICache:
    """测试ICache接口"""

    @pytest.mark.asyncio
    async def test_cache_set_and_get(self, mock_cache):
        """测试缓存的设置和获取"""
        await mock_cache.set("key1", "value1")
        value = await mock_cache.get("key1")
        assert value == "value1"

    @pytest.mark.asyncio
    async def test_cache_get_nonexistent_key(self, mock_cache):
        """测试获取不存在的键"""
        value = await mock_cache.get("nonexistent")
        assert value is None

    @pytest.mark.asyncio
    async def test_cache_delete(self, mock_cache):
        """测试删除键"""
        await mock_cache.set("key1", "value1")
        await mock_cache.delete("key1")
        value = await mock_cache.get("key1")
        assert value is None

    @pytest.mark.asyncio
    async def test_cache_exists(self, mock_cache):
        """测试检查键是否存在"""
        await mock_cache.set("key1", "value1")
        assert await mock_cache.exists("key1") is True
        assert await mock_cache.exists("nonexistent") is False

    @pytest.mark.asyncio
    async def test_cache_expire(self, mock_cache):
        """测试设置过期时间"""
        await mock_cache.set("key1", "value1")
        await mock_cache.expire("key1", 60)
        # mock实现中不实际过期，但应该不抛出异常
        assert await mock_cache.exists("key1") is True

    @pytest.mark.asyncio
    async def test_cache_rpush_and_llen(self, mock_cache):
        """测试列表操作：rpush和llen"""
        await mock_cache.rpush("list1", "item1")
        await mock_cache.rpush("list1", "item2")
        assert await mock_cache.llen("list1") == 2

    @pytest.mark.asyncio
    async def test_cache_lindex(self, mock_cache):
        """测试获取列表元素"""
        await mock_cache.rpush("list1", "item1")
        await mock_cache.rpush("list1", "item2")
        assert await mock_cache.lindex("list1", 0) == "item1"
        assert await mock_cache.lindex("list1", 1) == "item2"
        assert await mock_cache.lindex("list1", 10) is None

    @pytest.mark.asyncio
    async def test_cache_llen_empty_list(self, mock_cache):
        """测试空列表的长度"""
        assert await mock_cache.llen("nonexistent") == 0


# =============================================================================
# IAIChunkBuffer Tests
# =============================================================================

class TestIAIChunkBuffer:
    """测试IAIChunkBuffer接口"""

    @pytest.mark.asyncio
    async def test_append_and_get_chunks(self, mock_chunk_buffer):
        """测试追加和获取分块"""
        msg_id = "msg_123"
        await mock_chunk_buffer.append_ai_chunk(msg_id, "Hello ")
        await mock_chunk_buffer.append_ai_chunk(msg_id, "World!")

        chunks = await mock_chunk_buffer.get_and_clear_ai_chunks(msg_id)
        assert chunks == "Hello World!"

    @pytest.mark.asyncio
    async def test_has_chunks(self, mock_chunk_buffer):
        """测试检查是否有分块"""
        msg_id = "msg_123"
        assert await mock_chunk_buffer.has_chunks(msg_id) is False

        await mock_chunk_buffer.append_ai_chunk(msg_id, "Hello")
        assert await mock_chunk_buffer.has_chunks(msg_id) is True

    @pytest.mark.asyncio
    async def test_get_chunks_without_clear(self, mock_chunk_buffer):
        """测试获取分块但不清除"""
        msg_id = "msg_123"
        await mock_chunk_buffer.append_ai_chunk(msg_id, "Hello")

        chunks1 = await mock_chunk_buffer.get_chunks_without_clear(msg_id)
        chunks2 = await mock_chunk_buffer.get_chunks_without_clear(msg_id)

        assert chunks1 == "Hello"
        assert chunks2 == "Hello"

    @pytest.mark.asyncio
    async def test_get_and_clear_chunks(self, mock_chunk_buffer):
        """测试获取并清除分块"""
        msg_id = "msg_123"
        await mock_chunk_buffer.append_ai_chunk(msg_id, "Hello")

        chunks1 = await mock_chunk_buffer.get_and_clear_ai_chunks(msg_id)
        chunks2 = await mock_chunk_buffer.get_and_clear_ai_chunks(msg_id)

        assert chunks1 == "Hello"
        assert chunks2 == ""

    @pytest.mark.asyncio
    async def test_multiple_messages(self, mock_chunk_buffer):
        """测试多个消息的分块"""
        msg_id1 = "msg_1"
        msg_id2 = "msg_2"

        await mock_chunk_buffer.append_ai_chunk(msg_id1, "Message 1")
        await mock_chunk_buffer.append_ai_chunk(msg_id2, "Message 2")

        chunks1 = await mock_chunk_buffer.get_and_clear_ai_chunks(msg_id1)
        chunks2 = await mock_chunk_buffer.get_and_clear_ai_chunks(msg_id2)

        assert chunks1 == "Message 1"
        assert chunks2 == "Message 2"


# =============================================================================
# IConversationCache Tests
# =============================================================================

class TestIConversationCache:
    """测试IConversationCache接口"""

    @pytest.mark.asyncio
    async def test_get_empty_conversation(self, mock_conversation_cache):
        """测试获取空的会话历史"""
        messages = await mock_conversation_cache.get_conversation("conv_123")
        assert messages == []

    @pytest.mark.asyncio
    async def test_append_and_get_messages(self, mock_conversation_cache, sample_message):
        """测试追加和获取消息"""
        conv_id = "conv_123"
        await mock_conversation_cache.append_message(conv_id, sample_message)

        messages = await mock_conversation_cache.get_conversation(conv_id)
        assert len(messages) == 1
        assert messages[0].role == "user"
        assert messages[0].content == "Hello, world!"

    @pytest.mark.asyncio
    async def test_append_multiple_messages(self, mock_conversation_cache):
        """测试追加多条消息"""
        conv_id = "conv_123"
        msg1 = AgentMessage(role="user", content="Hello")
        msg2 = AgentMessage(role="assistant", content="Hi there")

        await mock_conversation_cache.append_message(conv_id, msg1)
        await mock_conversation_cache.append_message(conv_id, msg2)

        messages = await mock_conversation_cache.get_conversation(conv_id)
        assert len(messages) == 2

    @pytest.mark.asyncio
    async def test_invalidate_conversation(self, mock_conversation_cache, sample_message):
        """测试使会话失效"""
        conv_id = "conv_123"
        await mock_conversation_cache.append_message(conv_id, sample_message)
        await mock_conversation_cache.invalidate(conv_id)

        messages = await mock_conversation_cache.get_conversation(conv_id)
        assert messages == []

    @pytest.mark.asyncio
    async def test_multiple_conversations(self, mock_conversation_cache):
        """测试多个会话隔离"""
        conv1 = "conv_1"
        conv2 = "conv_2"

        await mock_conversation_cache.append_message(conv1, AgentMessage(role="user", content="Message 1"))
        await mock_conversation_cache.append_message(conv2, AgentMessage(role="user", content="Message 2"))

        messages1 = await mock_conversation_cache.get_conversation(conv1)
        messages2 = await mock_conversation_cache.get_conversation(conv2)

        assert len(messages1) == 1
        assert len(messages2) == 1
        assert messages1[0].content == "Message 1"
        assert messages2[0].content == "Message 2"


# =============================================================================
# IConversationStorage Tests
# =============================================================================

class TestIConversationStorage:
    """测试IConversationStorage接口"""

    @pytest.mark.asyncio
    async def test_start_service(self, mock_conversation_storage):
        """测试启动服务"""
        assert mock_conversation_storage.started is False
        await mock_conversation_storage.start()
        assert mock_conversation_storage.started is True

    @pytest.mark.asyncio
    async def test_get_conversation(self, mock_conversation_storage):
        """测试获取会话"""
        messages = await mock_conversation_storage.get_conversation("conv_123")
        assert messages == []

    @pytest.mark.asyncio
    async def test_save_message(self, mock_conversation_storage):
        """测试保存消息"""
        # 应该不抛出异常
        await mock_conversation_storage.save_message(
            conversation_id="conv_123",
            message_id="msg_456",
            role="user",
            content="Hello"
        )

    @pytest.mark.asyncio
    async def test_invalidate_cache(self, mock_conversation_storage):
        """测试使缓存失效"""
        # 应该不抛出异常
        await mock_conversation_storage.invalidate_cache("conv_123")


# =============================================================================
# IDistributedLock Tests
# =============================================================================

class TestIDistributedLock:
    """测试IDistributedLock接口"""

    @pytest.mark.asyncio
    async def test_acquire_lock(self, mock_distributed_lock):
        """测试获取锁"""
        result = await mock_distributed_lock.acquire("conv_123")
        assert result is True
        assert mock_distributed_lock.is_locked("conv_123") is True

    @pytest.mark.asyncio
    async def test_acquire_locked_conversation(self, mock_distributed_lock):
        """测试获取已锁定的会话"""
        await mock_distributed_lock.acquire("conv_123")
        result = await mock_distributed_lock.acquire("conv_123")
        assert result is False

    @pytest.mark.asyncio
    async def test_release_lock(self, mock_distributed_lock):
        """测试释放锁"""
        await mock_distributed_lock.acquire("conv_123")
        result = await mock_distributed_lock.release("conv_123")
        assert result is True
        assert mock_distributed_lock.is_locked("conv_123") is False

    @pytest.mark.asyncio
    async def test_release_nonexistent_lock(self, mock_distributed_lock):
        """测试释放不存在的锁"""
        result = await mock_distributed_lock.release("conv_123")
        assert result is False

    @pytest.mark.asyncio
    async def test_release_all_locks(self, mock_distributed_lock):
        """测试释放所有锁"""
        await mock_distributed_lock.acquire("conv_1")
        await mock_distributed_lock.acquire("conv_2")
        await mock_distributed_lock.acquire("conv_3")

        count = await mock_distributed_lock.release_all()
        assert count == 3
        assert mock_distributed_lock.get_active_lock_count() == 0

    @pytest.mark.asyncio
    async def test_get_active_locks(self, mock_distributed_lock):
        """测试获取活动锁"""
        await mock_distributed_lock.acquire("conv_1", ttl=60)
        await mock_distributed_lock.acquire("conv_2", ttl=120)

        locks = mock_distributed_lock.get_active_locks()
        assert len(locks) == 2
        assert "conv_1" in locks
        assert "conv_2" in locks
        assert locks["conv_1"]["ttl"] == 60

    @pytest.mark.asyncio
    async def test_get_active_lock_count(self, mock_distributed_lock):
        """测试获取活动锁数量"""
        assert mock_distributed_lock.get_active_lock_count() == 0

        await mock_distributed_lock.acquire("conv_1")
        await mock_distributed_lock.acquire("conv_2")

        assert mock_distributed_lock.get_active_lock_count() == 2


# =============================================================================
# IEventBus and Consumer Tests
# =============================================================================

class TestIEventBus:
    """测试IEventBus接口"""

    @pytest.mark.asyncio
    async def test_send_message(self, mock_event_bus, sample_base_message):
        """测试发送消息"""
        msg_id = await mock_event_bus.send("topic1", sample_base_message)
        assert msg_id is not None
        assert msg_id.startswith("msg_")

    @pytest.mark.asyncio
    async def test_read_message(self, mock_event_bus, sample_base_message):
        """测试读取消息"""
        await mock_event_bus.send("topic1", sample_base_message)

        messages = await mock_event_bus.read("topic1", "consumer1")
        assert len(messages) == 1
        assert messages[0].topic == "topic1"

    @pytest.mark.asyncio
    async def test_ack_message(self, mock_event_bus):
        """测试确认消息"""
        await mock_event_bus.ack("topic1", "consumer1", "msg_123")
        assert len(mock_event_bus._acked) == 1
        assert mock_event_bus._acked[0] == ("topic1", "consumer1", "msg_123")

    @pytest.mark.asyncio
    async def test_create_consumer(self, mock_event_bus):
        """测试创建消费者"""
        consumer = mock_event_bus.create_consumer("topic1", "consumer1")
        assert consumer is not None
        assert consumer.name == "consumer1"
        assert consumer.topic == "topic1"

    @pytest.mark.asyncio
    async def test_clear_topic(self, mock_event_bus, sample_base_message):
        """测试清除topic"""
        await mock_event_bus.send("topic1", sample_base_message)
        await mock_event_bus.clear_topic("topic1")

        messages = await mock_event_bus.read("topic1", "consumer1")
        assert len(messages) == 0


class TestConsumer:
    """测试Consumer类"""

    @pytest.mark.asyncio
    async def test_consumer_start_and_stop(self, mock_event_bus):
        """测试消费者启动和停止"""
        consumer = mock_event_bus.create_consumer("topic1", "consumer1")

        async def handler(msg):
            pass

        await consumer.start(handler)
        assert consumer._running is True

        await consumer.stop()
        assert consumer._running is False

    @pytest.mark.asyncio
    async def test_consumer_ack(self, mock_event_bus):
        """测试消费者确认消息"""
        consumer = mock_event_bus.create_consumer("topic1", "consumer1")
        await consumer.ack("msg_123")

        assert len(mock_event_bus._acked) == 1

    @pytest.mark.asyncio
    async def test_consumer_double_start(self, mock_event_bus):
        """测试重复启动消费者"""
        consumer = mock_event_bus.create_consumer("topic1", "consumer1")

        async def handler(msg):
            pass

        await consumer.start(handler)
        task = consumer._worker_task

        # 重复启动应该不创建新任务
        await consumer.start(handler)
        assert consumer._worker_task == task

        await consumer.stop()

    @pytest.mark.asyncio
    async def test_consumer_message_processing(self, mock_event_bus, sample_base_message):
        """测试消费者消息处理"""
        consumer = mock_event_bus.create_consumer("topic1", "consumer1")

        processed_messages = []

        async def handler(msg):
            processed_messages.append(msg)

        # 发送消息
        await mock_event_bus.send("topic1", sample_base_message)

        # 启动消费者并等待处理
        await consumer.start(handler, count=10, block=100)
        await asyncio.sleep(0.1)  # 给时间让消息处理
        await consumer.stop()

        assert len(processed_messages) == 1


# =============================================================================
# IFileStorage Tests
# =============================================================================

class TestIFileStorage:
    """测试IFileStorage接口"""

    @pytest.mark.asyncio
    async def test_save_file(self, mock_file_storage):
        """测试保存文件"""
        content = b"Hello, World!"
        metadata = await mock_file_storage.save_file(
            user_email="user@example.com",
            filename="test.txt",
            file_content=content,
            content_type="text/plain"
        )

        assert metadata.filename == "test.txt"
        assert metadata.file_size == len(content)
        assert metadata.content_type == "text/plain"
        assert metadata.user_email == "user@example.com"

    @pytest.mark.asyncio
    async def test_get_file(self, mock_file_storage):
        """测试获取文件"""
        content = b"Hello, World!"
        saved_metadata = await mock_file_storage.save_file(
            user_email="user@example.com",
            filename="test.txt",
            file_content=content,
            content_type="text/plain"
        )

        result = await mock_file_storage.get_file(saved_metadata.file_id, "user@example.com")
        assert result is not None
        retrieved_content, metadata = result
        assert retrieved_content == content
        assert metadata.filename == "test.txt"

    @pytest.mark.asyncio
    async def test_get_file_wrong_user(self, mock_file_storage):
        """测试获取其他用户的文件"""
        content = b"Hello, World!"
        saved_metadata = await mock_file_storage.save_file(
            user_email="user1@example.com",
            filename="test.txt",
            file_content=content,
            content_type="text/plain"
        )

        result = await mock_file_storage.get_file(saved_metadata.file_id, "user2@example.com")
        assert result is None

    @pytest.mark.asyncio
    async def test_delete_file(self, mock_file_storage):
        """测试删除文件"""
        content = b"Hello, World!"
        saved_metadata = await mock_file_storage.save_file(
            user_email="user@example.com",
            filename="test.txt",
            file_content=content,
            content_type="text/plain"
        )

        result = await mock_file_storage.delete_file(saved_metadata.file_id, "user@example.com")
        assert result is True

        # 验证文件已删除
        get_result = await mock_file_storage.get_file(saved_metadata.file_id, "user@example.com")
        assert get_result is None

    @pytest.mark.asyncio
    async def test_delete_file_wrong_user(self, mock_file_storage):
        """测试删除其他用户的文件"""
        content = b"Hello, World!"
        saved_metadata = await mock_file_storage.save_file(
            user_email="user1@example.com",
            filename="test.txt",
            file_content=content,
            content_type="text/plain"
        )

        result = await mock_file_storage.delete_file(saved_metadata.file_id, "user2@example.com")
        assert result is False

    @pytest.mark.asyncio
    async def test_list_files(self, mock_file_storage):
        """测试列出文件"""
        await mock_file_storage.save_file("user@example.com", "file1.txt", b"content1", "text/plain")
        await mock_file_storage.save_file("user@example.com", "file2.txt", b"content2", "text/plain")
        await mock_file_storage.save_file("other@example.com", "file3.txt", b"content3", "text/plain")

        user_files = await mock_file_storage.list_files("user@example.com")
        assert len(user_files) == 2
        assert all(f.user_email == "user@example.com" for f in user_files)

    @pytest.mark.asyncio
    async def test_get_file_metadata(self, mock_file_storage):
        """测试获取文件元数据"""
        content = b"Hello, World!"
        saved_metadata = await mock_file_storage.save_file(
            user_email="user@example.com",
            filename="test.txt",
            file_content=content,
            content_type="text/plain"
        )

        metadata = await mock_file_storage.get_file_metadata(saved_metadata.file_id, "user@example.com")
        assert metadata is not None
        assert metadata.filename == "test.txt"
        assert metadata.file_size == len(content)


# =============================================================================
# IVectorDatabase Tests
# =============================================================================

class TestIVectorDatabase:
    """测试IVectorDatabase接口"""

    @pytest.mark.asyncio
    async def test_create_collection(self, mock_vector_db):
        """测试创建集合"""
        result = await mock_vector_db.create_collection("user@example.com", "test_collection")
        assert result is True

        # 重复创建应该失败
        result = await mock_vector_db.create_collection("user@example.com", "test_collection")
        assert result is False

    @pytest.mark.asyncio
    async def test_delete_collection(self, mock_vector_db):
        """测试删除集合"""
        await mock_vector_db.create_collection("user@example.com", "test_collection")
        result = await mock_vector_db.delete_collection("user@example.com", "test_collection")
        assert result is True

        # 删除不存在的集合应该失败
        result = await mock_vector_db.delete_collection("user@example.com", "nonexistent")
        assert result is False

    @pytest.mark.asyncio
    async def test_list_collections(self, mock_vector_db):
        """测试列出集合"""
        await mock_vector_db.create_collection("user@example.com", "collection1")
        await mock_vector_db.create_collection("user@example.com", "collection2")
        await mock_vector_db.create_collection("other@example.com", "collection3")

        collections = await mock_vector_db.list_collections("user@example.com")
        assert len(collections) == 2
        assert "collection1" in collections
        assert "collection2" in collections
        assert "collection3" not in collections

    @pytest.mark.asyncio
    async def test_collection_exists(self, mock_vector_db):
        """测试检查集合是否存在"""
        await mock_vector_db.create_collection("user@example.com", "test_collection")

        assert await mock_vector_db.collection_exists("user@example.com", "test_collection") is True
        assert await mock_vector_db.collection_exists("user@example.com", "nonexistent") is False

    @pytest.mark.asyncio
    async def test_add_documents(self, mock_vector_db):
        """测试添加文档"""
        await mock_vector_db.create_collection("user@example.com", "test_collection")

        docs = [
            Document(id="doc1", text="Hello world", metadata={"key": "value1"}),
            Document(id="doc2", text="Test document", metadata={"key": "value2"}),
        ]

        ids = await mock_vector_db.add_documents("user@example.com", "test_collection", docs)
        assert len(ids) == 2
        assert "doc1" in ids
        assert "doc2" in ids

    @pytest.mark.asyncio
    async def test_add_documents_to_nonexistent_collection(self, mock_vector_db):
        """测试向不存在的集合添加文档"""
        docs = [Document(id="doc1", text="Hello", metadata={})]
        ids = await mock_vector_db.add_documents("user@example.com", "nonexistent", docs)
        assert len(ids) == 0

    @pytest.mark.asyncio
    async def test_delete_documents(self, mock_vector_db):
        """测试删除文档"""
        await mock_vector_db.create_collection("user@example.com", "test_collection")

        docs = [
            Document(id="doc1", text="Hello", metadata={}),
            Document(id="doc2", text="World", metadata={}),
        ]
        await mock_vector_db.add_documents("user@example.com", "test_collection", docs)

        count = await mock_vector_db.delete_documents(
            "user@example.com", "test_collection", ["doc1"]
        )
        assert count == 1

    @pytest.mark.asyncio
    async def test_search(self, mock_vector_db):
        """测试搜索"""
        await mock_vector_db.create_collection("user@example.com", "test_collection")

        docs = [
            Document(id="doc1", text="Hello world", metadata={"category": "greeting"}),
            Document(id="doc2", text="Test document", metadata={"category": "test"}),
        ]
        await mock_vector_db.add_documents("user@example.com", "test_collection", docs)

        results = await mock_vector_db.search("user@example.com", "test_collection", "Hello")
        assert len(results) > 0
        assert all(isinstance(r, SearchResult) for r in results)

    @pytest.mark.asyncio
    async def test_get_document(self, mock_vector_db):
        """测试获取单个文档"""
        await mock_vector_db.create_collection("user@example.com", "test_collection")

        doc = Document(id="doc1", text="Hello world", metadata={"key": "value"})
        await mock_vector_db.add_documents("user@example.com", "test_collection", [doc])

        retrieved = await mock_vector_db.get_document(
            "user@example.com", "test_collection", "doc1"
        )
        assert retrieved is not None
        assert retrieved.id == "doc1"
        assert retrieved.text == "Hello world"

    @pytest.mark.asyncio
    async def test_count_documents(self, mock_vector_db):
        """测试统计文档数量"""
        await mock_vector_db.create_collection("user@example.com", "test_collection")

        docs = [
            Document(id="doc1", text="Hello", metadata={}),
            Document(id="doc2", text="World", metadata={}),
            Document(id="doc3", text="Test", metadata={}),
        ]
        await mock_vector_db.add_documents("user@example.com", "test_collection", docs)

        count = await mock_vector_db.count_documents("user@example.com", "test_collection")
        assert count == 3

    @pytest.mark.asyncio
    async def test_count_documents_nonexistent_collection(self, mock_vector_db):
        """测试统计不存在的集合的文档数量"""
        count = await mock_vector_db.count_documents("user@example.com", "nonexistent")
        assert count == 0


# =============================================================================
# Data Class Tests
# =============================================================================

class TestDataClasses:
    """测试数据类"""

    def test_file_metadata_to_dict(self):
        """测试FileMetadata转换为字典"""
        metadata = FileMetadata(
            file_id="file_123",
            filename="test.txt",
            file_path="/files/test.txt",
            file_size=1024,
            content_type="text/plain",
            user_email="user@example.com",
            upload_time=datetime(2025, 1, 1, 12, 0, 0)
        )

        result = metadata.to_dict()
        assert result["file_id"] == "file_123"
        assert result["filename"] == "test.txt"
        assert result["file_size"] == 1024
        assert result["content_type"] == "text/plain"
        assert result["user_email"] == "user@example.com"
        assert "upload_time" in result

    def test_document_dataclass(self):
        """测试Document数据类"""
        doc = Document(
            id="doc1",
            text="Hello world",
            metadata={"key": "value"},
            embedding=[0.1, 0.2, 0.3]
        )

        assert doc.id == "doc1"
        assert doc.text == "Hello world"
        assert doc.metadata == {"key": "value"}
        assert doc.embedding == [0.1, 0.2, 0.3]

    def test_search_result_dataclass(self):
        """测试SearchResult数据类"""
        result = SearchResult(
            id="doc1",
            text="Hello world",
            metadata={"key": "value"},
            score=0.95
        )

        assert result.id == "doc1"
        assert result.text == "Hello world"
        assert result.metadata == {"key": "value"}
        assert result.score == 0.95

    def test_stream_message_dataclass(self):
        """测试StreamMessage数据类"""
        msg = StreamMessage(
            id="msg_123",
            topic="topic1",
            message=UserInputMessage(
                request_id="req_1",
                conversation_id="conv_1",
                content="Test"
            )
        )

        assert msg.id == "msg_123"
        assert msg.topic == "topic1"
        assert isinstance(msg.message, BaseMessage)


# =============================================================================
# Edge Cases and Error Handling Tests
# =============================================================================

class TestEdgeCases:
    """测试边界条件和异常处理"""

    @pytest.mark.asyncio
    async def test_cache_with_empty_string(self, mock_cache):
        """测试缓存空字符串"""
        await mock_cache.set("key", "")
        value = await mock_cache.get("key")
        assert value == ""

    @pytest.mark.asyncio
    async def test_cache_with_special_characters(self, mock_cache):
        """测试缓存包含特殊字符的键值"""
        special_key = "key:with:colons"
        special_value = "value\nwith\nnewlines"
        await mock_cache.set(special_key, special_value)
        value = await mock_cache.get(special_key)
        assert value == special_value

    @pytest.mark.asyncio
    async def test_chunk_buffer_empty_chunks(self, mock_chunk_buffer):
        """测试空分块缓冲区"""
        result = await mock_chunk_buffer.get_and_clear_ai_chunks("nonexistent")
        assert result == ""

    @pytest.mark.asyncio
    async def test_conversation_cache_isolation(self, mock_conversation_cache):
        """测试会话缓存隔离"""
        msg = AgentMessage(role="user", content="Test")
        await mock_conversation_cache.append_message("conv1", msg)
        await mock_conversation_cache.invalidate("conv2")  # 不影响conv1

        messages = await mock_conversation_cache.get_conversation("conv1")
        assert len(messages) == 1

    @pytest.mark.asyncio
    async def test_distributed_lock_concurrent_access(self, mock_distributed_lock):
        """测试分布式锁并发访问"""
        # 第一个获取锁
        acquired1 = await mock_distributed_lock.acquire("conv_123")
        # 第二个应该失败
        acquired2 = await mock_distributed_lock.acquire("conv_123")

        assert acquired1 is True
        assert acquired2 is False

    @pytest.mark.asyncio
    async def test_event_bus_empty_topic(self, mock_event_bus):
        """测试读取空topic"""
        messages = await mock_event_bus.read("nonexistent", "consumer1")
        assert messages == []

    @pytest.mark.asyncio
    async def test_file_storage_empty_file(self, mock_file_storage):
        """测试保存空文件"""
        metadata = await mock_file_storage.save_file(
            user_email="user@example.com",
            filename="empty.txt",
            file_content=b"",
            content_type="text/plain"
        )
        assert metadata.file_size == 0

    @pytest.mark.asyncio
    async def test_vector_db_empty_search(self, mock_vector_db):
        """测试空集合的搜索"""
        await mock_vector_db.create_collection("user@example.com", "empty_collection")
        results = await mock_vector_db.search(
            "user@example.com", "empty_collection", "query"
        )
        assert results == []

    @pytest.mark.asyncio
    async def test_vector_db_user_isolation(self, mock_vector_db):
        """测试向量数据库用户隔离"""
        await mock_vector_db.create_collection("user1@example.com", "collection")
        await mock_vector_db.create_collection("user2@example.com", "collection")

        user1_collections = await mock_vector_db.list_collections("user1@example.com")
        user2_collections = await mock_vector_db.list_collections("user2@example.com")

        assert len(user1_collections) == 1
        assert len(user2_collections) == 1
