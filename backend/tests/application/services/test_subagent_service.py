"""
子代理服务单元测试
"""

import pytest
import json
import asyncio
from unittest.mock import Mock, AsyncMock, MagicMock, patch
from datetime import datetime

from app.application.services.subagent import SubagentService
from app.application.schema.message import FinishMessage, UserInputMessage
from app.database.schema import Conversation


@pytest.fixture
def mock_event_bus():
    """Mock事件总线"""
    event_bus = AsyncMock()
    consumer = AsyncMock()
    consumer.start = AsyncMock()
    consumer.stop = AsyncMock()
    event_bus.create_consumer = Mock(return_value=consumer)
    event_bus.send = AsyncMock()
    return event_bus


@pytest.fixture
def mock_distributed_lock():
    """Mock分布式锁"""
    lock = AsyncMock()
    lock.acquire = AsyncMock(return_value=True)
    lock.release = AsyncMock()
    return lock


@pytest.fixture
def mock_conversation_storage():
    """Mock对话存储"""
    storage = AsyncMock()
    storage.start = AsyncMock()
    storage.save_message = AsyncMock()
    storage.get_conversation = AsyncMock(return_value=[])
    return storage


@pytest.fixture
def mock_cache():
    """Mock缓存"""
    cache = AsyncMock()
    cache.get = AsyncMock(return_value=None)
    cache.set = AsyncMock()
    cache.rpush = AsyncMock()
    cache.expire = AsyncMock()
    cache.llen = AsyncMock(return_value=0)
    cache.lindex = AsyncMock(return_value=None)
    cache.delete = AsyncMock()
    return cache


@pytest.fixture
def subagent_service(mock_event_bus, mock_distributed_lock, mock_conversation_storage, mock_cache):
    """创建子代理服务实例"""
    service = SubagentService(
        event_bus=mock_event_bus,
        distributed_lock=mock_distributed_lock,
        conversation_storage=mock_conversation_storage,
        cache=mock_cache,
        consumer_name="test_subagent_service"
    )
    return service


@pytest.mark.asyncio
class TestSubagentServiceInitialization:
    """测试子代理服务初始化"""

    async def test_initialization(self, subagent_service):
        """测试服务初始化"""
        assert subagent_service.event_bus is not None
        assert subagent_service.distributed_lock is not None
        assert subagent_service.conversation_storage is not None
        assert subagent_service.cache is not None
        assert subagent_service.consumer_name == "test_subagent_service"
        assert subagent_service._running is False
        assert subagent_service._CACHE_KEY_PREFIX == "subagent:"
        assert subagent_service._PHASE_KEY == "subagent:phase"
        assert subagent_service._PENDING_RESULTS_KEY == "subagent:pending_results"

    async def test_initialization_with_default_consumer_name(self, mock_event_bus, mock_distributed_lock, mock_conversation_storage, mock_cache):
        """测试使用默认消费者名称初始化"""
        service = SubagentService(
            event_bus=mock_event_bus,
            distributed_lock=mock_distributed_lock,
            conversation_storage=mock_conversation_storage,
            cache=mock_cache
        )
        assert service.consumer_name is not None
        assert service.consumer_name.startswith("subagent_service_")


@pytest.mark.asyncio
class TestSubagentServiceLifecycle:
    """测试子代理服务生命周期"""

    async def test_start_service(self, subagent_service, mock_event_bus, mock_conversation_storage):
        """测试启动服务"""
        await subagent_service.start()

        mock_conversation_storage.start.assert_called_once()
        subagent_service._consumer.start.assert_called_once_with(subagent_service._handle_message)
        assert subagent_service._running is True

    async def test_start_already_running_service(self, subagent_service):
        """测试启动已运行的服务"""
        subagent_service._running = True
        await subagent_service.start()

        # 应该不会再次启动
        subagent_service._consumer.start.assert_not_called()

    async def test_stop_service(self, subagent_service):
        """测试停止服务"""
        subagent_service._running = True
        await subagent_service.stop()

        subagent_service._consumer.stop.assert_called_once()
        assert subagent_service._running is False


@pytest.mark.asyncio
class TestSubagentServiceMessageHandling:
    """测试消息处理"""

    async def test_handle_finish_message(self, subagent_service, mock_distributed_lock, mock_cache):
        """测试处理完成消息"""
        finish_msg = FinishMessage(
            request_id="test_request_id",
            conversation_id="test_conversation_id",
            meta={"needs_summary": True}
        )

        mock_cache.get = AsyncMock(return_value="1")

        await subagent_service._handle_message(finish_msg)

        mock_distributed_lock.acquire.assert_called_once_with("subagent:finish:test_conversation_id", timeout=10.0)
        mock_distributed_lock.release.assert_called_once()

    async def test_handle_non_finish_message(self, subagent_service):
        """测试处理非完成消息"""
        from app.application.schema.message import UserInputMessage

        user_msg = UserInputMessage(
            request_id="test_request_id",
            conversation_id="test_conversation_id",
            content="test content"
        )

        # 应该不处理非FinishMessage
        await subagent_service._handle_message(user_msg)
        # 不会抛出异常

    async def test_handle_finish_message_without_lock(self, subagent_service, mock_distributed_lock, mock_cache):
        """测试未获取到锁时的处理"""
        finish_msg = FinishMessage(
            request_id="test_request_id",
            conversation_id="test_conversation_id",
        )

        mock_distributed_lock.acquire = AsyncMock(return_value=False)

        await subagent_service._handle_message(finish_msg)

        # 应该返回而不处理
        mock_cache.get.assert_not_called()


@pytest.mark.asyncio
class TestSubagentServicePhaseManagement:
    """测试阶段管理"""

    async def test_get_phase_default(self, subagent_service, mock_cache):
        """测试获取默认阶段"""
        mock_cache.get = AsyncMock(return_value=None)

        phase = await subagent_service._get_phase("test_conversation_id")

        assert phase == 1
        mock_cache.get.assert_called_once_with("subagent:phase:test_conversation_id")

    async def test_get_phase_existing(self, subagent_service, mock_cache):
        """测试获取已存在的阶段"""
        mock_cache.get = AsyncMock(return_value="2")

        phase = await subagent_service._get_phase("test_conversation_id")

        assert phase == 2

    async def test_set_phase(self, subagent_service, mock_cache):
        """测试设置阶段"""
        await subagent_service._set_phase("test_conversation_id", 2)

        mock_cache.set.assert_called_once_with("subagent:phase:test_conversation_id", "2", ex=3600)


@pytest.mark.asyncio
class TestSubagentServiceFirstFinish:
    """测试第一次完成处理"""

    async def test_handle_first_finish_with_summary(self, subagent_service, mock_event_bus, mock_cache):
        """测试第一次完成并请求摘要"""
        subagent_conversation_id = "test_subagent_id"

        await subagent_service._handle_first_finish(subagent_conversation_id, needs_summary=True)

        mock_cache.set.assert_called_once_with("subagent:phase:test_subagent_id", "2", ex=3600)
        mock_event_bus.send.assert_called_once()

        # 验证发送的消息
        sent_message = mock_event_bus.send.call_args[0][1]
        assert isinstance(sent_message, UserInputMessage)
        assert sent_message.conversation_id == subagent_conversation_id
        assert "总结" in sent_message.content
        assert sent_message.meta.get("is_summary_request") is True

    async def test_handle_first_finish_without_summary(self, subagent_service, mock_event_bus, mock_cache):
        """测试第一次完成但不请求摘要"""
        subagent_conversation_id = "test_subagent_id"

        await subagent_service._handle_first_finish(subagent_conversation_id, needs_summary=False)

        # 应该仍然发送消息但标记不需要摘要
        sent_message = mock_event_bus.send.call_args[0][1]
        assert sent_message.meta.get("needs_summary") is False


@pytest.mark.asyncio
class TestSubagentServiceSecondFinish:
    """测试第二次完成处理"""

    async def test_handle_second_finish_with_summary(self, subagent_service, mock_cache, mock_conversation_storage):
        """测试第二次完成并存储摘要"""
        subagent_conversation_id = "test_subagent_id"
        parent_conversation_id = "test_parent_id"

        # Mock获取摘要
        mock_conversation_storage.get_conversation = AsyncMock(return_value=[
            Mock(role="user", content="user message"),
            Mock(role="assistant", content="This is the summary")
        ])

        # Mock获取父对话ID
        with patch.object(subagent_service, '_get_parent_conversation_id', return_value=parent_conversation_id):
            await subagent_service._handle_second_finish(subagent_conversation_id, needs_summary=True)

        # 验证结果被添加到待处理列表
        mock_cache.rpush.assert_called_once()
        mock_cache.expire.assert_called_once()

    async def test_handle_second_finish_without_summary(self, subagent_service, mock_cache):
        """测试第二次完成但不存储摘要"""
        subagent_conversation_id = "test_subagent_id"

        await subagent_service._handle_second_finish(subagent_conversation_id, needs_summary=False)

        # 应该跳过存储
        mock_cache.rpush.assert_not_called()

    async def test_handle_second_finish_no_parent_conversation(self, subagent_service, mock_conversation_storage):
        """测试第二次完成但找不到父对话"""
        subagent_conversation_id = "test_subagent_id"

        mock_conversation_storage.get_conversation = AsyncMock(return_value=[
            Mock(role="assistant", content="Summary")
        ])

        with patch.object(subagent_service, '_get_parent_conversation_id', return_value=None):
            await subagent_service._handle_second_finish(subagent_conversation_id, needs_summary=True)

        # 应该不添加结果
        subagent_service.cache.rpush.assert_not_called()


@pytest.mark.asyncio
class TestSubagentServiceSpawn:
    """测试派生子代理"""

    async def test_spawn_subagent(self, subagent_service, mock_event_bus):
        """测试派生子代理"""
        parent_conversation_id = "parent_id"
        task_description = "Test task for subagent"

        with patch('app.application.services.subagent.get_async_session') as mock_session_getter:
            mock_session = AsyncMock()
            mock_conversation = Mock()
            mock_conversation.id = "new_subagent_id"
            mock_session.add = Mock()
            mock_session.commit = AsyncMock()
            mock_session.refresh = AsyncMock()
            mock_session.__aenter__ = AsyncMock(return_value=mock_session)
            mock_session.__aexit__ = AsyncMock()
            mock_session_getter.return_value = mock_session

            subagent_id = await subagent_service.spawn_subagent(
                parent_conversation_id=parent_conversation_id,
                task_description=task_description,
                agent_name="subagent",
                context_builder_name="default",
                needs_summary=True
            )

        assert subagent_id == "new_subagent_id"
        mock_event_bus.send.assert_called_once()

        # 验证发送的消息
        sent_message = mock_event_bus.send.call_args[0][1]
        assert isinstance(sent_message, UserInputMessage)
        assert sent_message.conversation_id == subagent_id
        assert sent_message.content == task_description

    async def test_spawn_subagent_with_custom_meta(self, subagent_service, mock_event_bus):
        """测试使用自定义元数据派生子代理"""
        parent_conversation_id = "parent_id"
        task_description = "Test task"
        custom_meta = {"custom_key": "custom_value"}

        with patch('app.application.services.subagent.get_async_session') as mock_session_getter:
            mock_session = AsyncMock()
            mock_conversation = Mock()
            mock_conversation.id = "new_subagent_id"
            mock_session.add = Mock()
            mock_session.commit = AsyncMock()
            mock_session.refresh = AsyncMock()
            mock_session.__aenter__ = AsyncMock(return_value=mock_session)
            mock_session.__aexit__ = AsyncMock()
            mock_session_getter.return_value = mock_session

            await subagent_service.spawn_subagent(
                parent_conversation_id=parent_conversation_id,
                task_description=task_description,
                meta=custom_meta
            )

        # 验证消息元数据包含自定义字段
        sent_message = mock_event_bus.send.call_args[0][1]
        assert sent_message.meta.get("custom_key") == "custom_value"


@pytest.mark.asyncio
class TestSubagentServiceResults:
    """测试结果管理"""

    async def test_add_pending_result(self, subagent_service, mock_cache):
        """测试添加待处理结果"""
        parent_conversation_id = "parent_id"
        result = {
            "subagent_conversation_id": "subagent_id",
            "summary": "Test summary",
            "status": "completed"
        }

        await subagent_service._add_pending_result(parent_conversation_id, result)

        mock_cache.rpush.assert_called_once()
        mock_cache.expire.assert_called_once()

    async def test_get_pending_results_empty(self, subagent_service, mock_cache):
        """测试获取空的待处理结果"""
        mock_cache.llen = AsyncMock(return_value=0)

        results = await subagent_service._get_pending_results("parent_id")

        assert results == []
        mock_cache.llen.assert_called_once()
        mock_cache.lindex.assert_not_called()

    async def test_get_pending_results_with_data(self, subagent_service, mock_cache):
        """测试获取有数据的待处理结果"""
        result_data = json.dumps({
            "subagent_conversation_id": "subagent_id",
            "summary": "Test summary"
        })

        mock_cache.llen = AsyncMock(return_value=1)
        mock_cache.lindex = AsyncMock(return_value=result_data)

        results = await subagent_service._get_pending_results("parent_id")

        assert len(results) == 1
        assert results[0]["subagent_conversation_id"] == "subagent_id"

    async def test_remove_pending_result(self, subagent_service, mock_cache):
        """测试删除待处理结果"""
        result1 = {"subagent_conversation_id": "subagent_1", "summary": "Summary 1"}
        result2 = {"subagent_conversation_id": "subagent_2", "summary": "Summary 2"}

        mock_cache.llen = AsyncMock(return_value=2)
        mock_cache.lindex = AsyncMock(side_effect=[
            json.dumps(result1),
            json.dumps(result2)
        ])

        await subagent_service._remove_pending_result("parent_id", "subagent_1")

        # 验证删除后只剩下subagent_2
        mock_cache.delete.assert_called_once()
        assert mock_cache.rpush.call_count == 1  # 只推送剩下的一个结果

    async def test_clear_pending_results(self, subagent_service, mock_cache):
        """测试清空待处理结果"""
        await subagent_service._clear_pending_results("parent_id")

        mock_cache.delete.assert_called_once_with("subagent:pending_results:parent_id")

    async def test_get_subagent_result(self, subagent_service, mock_cache, mock_conversation_storage):
        """测试获取子代理结果"""
        parent_conversation_id = "parent_id"
        results = [
            {
                "subagent_conversation_id": "subagent_1",
                "summary": "Summary 1",
                "status": "completed"
            }
        ]

        mock_cache.llen = AsyncMock(return_value=1)
        mock_cache.lindex = AsyncMock(return_value=json.dumps(results[0]))

        returned_results = await subagent_service.get_subagent_result(parent_conversation_id)

        assert len(returned_results) == 1
        mock_conversation_storage.save_message.assert_called_once()
        mock_cache.delete.assert_called_once()  # 清空结果

    async def test_get_subagent_result_empty(self, subagent_service, mock_cache):
        """测试获取空的子代理结果"""
        mock_cache.llen = AsyncMock(return_value=0)

        results = await subagent_service.get_subagent_result("parent_id")

        assert results == []
        mock_cache.delete.assert_not_called()


@pytest.mark.asyncio
class TestSubagentServiceWait:
    """测试等待子代理"""

    async def test_wait_for_subagent_success(self, subagent_service, mock_cache):
        """测试成功等待子代理完成"""
        subagent_id = "subagent_id"
        parent_id = "parent_id"
        result = {
            "subagent_conversation_id": subagent_id,
            "summary": "Completed task",
            "status": "completed"
        }

        # 第一次调用返回结果
        mock_cache.llen = AsyncMock(return_value=1)
        mock_cache.lindex = AsyncMock(return_value=json.dumps(result))

        returned_result = await subagent_service.wait_for_subagent(subagent_id, parent_id, timeout=5.0)

        assert returned_result["subagent_conversation_id"] == subagent_id
        # 验证结果被移除
        mock_cache.delete.assert_called_once()

    async def test_wait_for_subagent_timeout(self, subagent_service, mock_cache):
        """测试等待子代理超时"""
        subagent_id = "subagent_id"
        parent_id = "parent_id"

        # 模拟没有结果
        mock_cache.llen = AsyncMock(return_value=0)

        with pytest.raises(TimeoutError, match="Subagent.*timeout after"):
            # 使用短超时时间
            await subagent_service.wait_for_subagent(subagent_id, parent_id, timeout=0.1)

    async def test_wait_for_subagent_with_retry(self, subagent_service, mock_cache):
        """测试等待子代理时重试"""
        subagent_id = "subagent_id"
        parent_id = "parent_id"
        result = {
            "subagent_conversation_id": subagent_id,
            "summary": "Done",
            "status": "completed"
        }

        call_count = 0

        async def mock_llen(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                return 0  # 前两次返回空
            return 1  # 第三次返回结果

        mock_cache.llen = AsyncMock(side_effect=mock_llen)
        mock_cache.lindex = AsyncMock(return_value=json.dumps(result))

        returned_result = await subagent_service.wait_for_subagent(subagent_id, parent_id, timeout=2.0)

        assert returned_result["subagent_conversation_id"] == subagent_id


@pytest.mark.asyncio
class TestSubagentServiceHelperMethods:
    """测试辅助方法"""

    async def test_get_parent_conversation_id(self, subagent_service):
        """测试获取父对话ID"""
        subagent_id = "subagent_id"
        parent_id = "parent_id"

        mock_conversation = Mock()
        mock_conversation.meta = json.dumps({
            "parent_conversation_id": parent_id,
            "is_subagent": True
        })

        with patch('app.application.services.subagent.get_async_session') as mock_session_getter:
            mock_session = AsyncMock()
            mock_session.get = AsyncMock(return_value=mock_conversation)
            mock_session.__aenter__ = AsyncMock(return_value=mock_session)
            mock_session.__aexit__ = AsyncMock()
            mock_session_getter.return_value = mock_session

            result = await subagent_service._get_parent_conversation_id(subagent_id)

        assert result == parent_id

    async def test_get_parent_conversation_id_no_meta(self, subagent_service):
        """测试获取父对话ID但没有元数据"""
        subagent_id = "subagent_id"

        mock_conversation = Mock()
        mock_conversation.meta = None

        with patch('app.application.services.subagent.get_async_session') as mock_session_getter:
            mock_session = AsyncMock()
            mock_session.get = AsyncMock(return_value=mock_conversation)
            mock_session.__aenter__ = AsyncMock(return_value=mock_session)
            mock_session.__aexit__ = AsyncMock()
            mock_session_getter.return_value = mock_session

            result = await subagent_service._get_parent_conversation_id(subagent_id)

        assert result is None

    async def test_get_subagent_summary(self, subagent_service, mock_conversation_storage):
        """测试获取子代理摘要"""
        conversation_id = "conv_id"

        mock_conversation_storage.get_conversation = AsyncMock(return_value=[
            Mock(role="user", content="User message"),
            Mock(role="assistant", content="This is the summary"),
            Mock(role="assistant", content="Another message")
        ])

        summary = await subagent_service._get_subagent_summary(conversation_id)

        # 应该返回最后一个assistant消息
        assert summary == "This is the summary"

    async def test_get_subagent_summary_no_messages(self, subagent_service, mock_conversation_storage):
        """测试获取子代理摘要但没有消息"""
        conversation_id = "conv_id"

        mock_conversation_storage.get_conversation = AsyncMock(return_value=[])

        summary = await subagent_service._get_subagent_summary(conversation_id)

        assert summary == "Subagent task completed (no summary available)"

    async def test_get_subagent_summary_no_assistant_message(self, subagent_service, mock_conversation_storage):
        """测试获取子代理摘要但没有assistant消息"""
        conversation_id = "conv_id"

        mock_conversation_storage.get_conversation = AsyncMock(return_value=[
            Mock(role="user", content="User message")
        ])

        summary = await subagent_service._get_subagent_summary(conversation_id)

        assert summary == "Subagent task completed (no summary available)"
