"""
MessageOrchestrationService 单元测试
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch, call
from datetime import datetime

from app.application.services.orchestration import MessageOrchestrationService
from app.application.schema.message import (
    UserInputMessage,
    ToolResultMessage,
    AIChunkMessage,
    ToolCallMessage,
    ToolCallItem,
    FinishMessage,
    ErrorMessage,
    AgentTaskMessage,
    ToolExecutionMessage,
    TriggerType,
)


@pytest.fixture
def mock_event_bus():
    """模拟事件总线"""
    bus = AsyncMock()
    bus.create_consumer = MagicMock()
    return bus


@pytest.fixture
def mock_chunk_buffer():
    """模拟分块缓冲区"""
    buffer = AsyncMock()
    return buffer


@pytest.fixture
def mock_conversation_storage():
    """模拟会话存储"""
    storage = AsyncMock()
    return storage


@pytest.fixture
def orchestration_service(mock_event_bus, mock_chunk_buffer, mock_conversation_storage):
    """创建消息编排服务实例"""
    mock_consumer_cmd = MagicMock()
    mock_consumer_evt = MagicMock()

    mock_event_bus.create_consumer.side_effect = [mock_consumer_cmd, mock_consumer_evt]

    service = MessageOrchestrationService(
        event_bus=mock_event_bus,
        chunk_buffer=mock_chunk_buffer,
        conversation_storage=mock_conversation_storage,
        consumer_name="test_orchestration",
    )

    service._cmd_consumer = mock_consumer_cmd
    service._evt_consumer = mock_consumer_evt

    return service


class TestMessageOrchestrationServiceInit:
    """测试 MessageOrchestrationService 初始化"""

    def test_init_default_consumer_name(self, mock_event_bus, mock_chunk_buffer, mock_conversation_storage):
        """测试使用默认消费者名称初始化"""
        service = MessageOrchestrationService(
            event_bus=mock_event_bus,
            chunk_buffer=mock_chunk_buffer,
            conversation_storage=mock_conversation_storage,
        )

        assert service.event_bus == mock_event_bus
        assert service.chunk_buffer == mock_chunk_buffer
        assert service.storage == mock_conversation_storage
        assert service.running is False
        assert "orchestration_service" in service.consumer_name_prefix

    def test_init_custom_consumer_name(self, mock_event_bus, mock_chunk_buffer, mock_conversation_storage):
        """测试使用自定义消费者名称初始化"""
        service = MessageOrchestrationService(
            event_bus=mock_event_bus,
            chunk_buffer=mock_chunk_buffer,
            conversation_storage=mock_conversation_storage,
            consumer_name="custom_consumer",
        )

        assert service.consumer_name_prefix == "custom_consumer"

    def test_init_creates_consumers(self, mock_event_bus, mock_chunk_buffer, mock_conversation_storage):
        """测试初始化创建消费者"""
        service = MessageOrchestrationService(
            event_bus=mock_event_bus,
            chunk_buffer=mock_chunk_buffer,
            conversation_storage=mock_conversation_storage,
        )

        assert mock_event_bus.create_consumer.call_count == 2


class TestMessageOrchestrationServiceLifecycle:
    """测试服务生命周期"""

    @pytest.mark.asyncio
    async def test_start(self, orchestration_service):
        """测试启动服务"""
        await orchestration_service.start()

        assert orchestration_service.running is True
        orchestration_service._cmd_consumer.start.assert_called_once()
        orchestration_service._evt_consumer.start.assert_called_once()

    @pytest.mark.asyncio
    async def test_stop(self, orchestration_service):
        """测试停止服务"""
        orchestration_service.running = True

        await orchestration_service.stop()

        assert orchestration_service.running is False
        orchestration_service._cmd_consumer.stop.assert_called_once()
        orchestration_service._evt_consumer.stop.assert_called_once()


class TestHandleCmdStreamMessage:
    """测试命令流消息处理"""

    @pytest.mark.asyncio
    async def test_handle_user_input_message(self, orchestration_service):
        """测试处理用户输入消息"""
        message = UserInputMessage(
            request_id="test_req_id",
            conversation_id="test_conv_id",
            content="Hello",
            user_message_id="user_msg_123",
        )

        with patch("app.application.services.orchestration.generate_uuid", return_value="ai_msg_123"):
            await orchestration_service._handle_user_input(message)

        # 验证保存消息
        orchestration_service.storage.save_message.assert_called_once_with(
            conversation_id="test_req_id",
            message_id="user_msg_123",
            role="user",
            content="Hello",
        )

        # 验证发送任务消息
        assert orchestration_service.event_bus.send.call_count >= 1

    @pytest.mark.asyncio
    async def test_handle_tool_result_message(self, orchestration_service):
        """测试处理工具结果消息"""
        from app.application.schema.message import ToolResultItem

        message = ToolResultMessage(
            request_id="test_req_id",
            conversation_id="test_conv_id",
            tool_results=[
                ToolResultItem(
                    tool_call_id="tool_123",
                    success=True,
                    result="Result",
                )
            ],
        )

        with patch("app.application.services.orchestration.generate_uuid", return_value="new_ai_msg_123"):
            await orchestration_service._handle_tool_result(message)

        # 验证处理工具结果
        orchestration_service.storage.handle_tool_result.assert_called_once_with(message)

    @pytest.mark.asyncio
    async def test_handle_unknown_message_type(self, orchestration_service):
        """测试处理未知消息类型"""
        from app.application.schema.message import BaseMessage

        message = BaseMessage(
            request_id="test_req_id",
            conversation_id="test_conv_id",
            type="unknown_type",
        )

        # 不应该抛出异常
        await orchestration_service._handle_cmd_stream_message(message)


class TestHandleEvtStreamMessage:
    """测试事件流消息处理"""

    @pytest.mark.asyncio
    async def test_handle_ai_chunk_message(self, orchestration_service):
        """测试处理 AI 分块消息"""
        message = AIChunkMessage(
            request_id="test_req_id",
            conversation_id="test_conv_id",
            content="Hello world",
            meta={"ai_message_id": "ai_msg_123"},
        )

        await orchestration_service._handle_ai_chunk(message)

        # 验证追加分块
        orchestration_service.chunk_buffer.append_ai_chunk.assert_called_once_with(
            "ai_msg_123",
            "Hello world",
        )

        # 验证转发到响应流
        orchestration_service.event_bus.send.assert_called_once()

    @pytest.mark.asyncio
    async def test_handle_tool_call_message(self, orchestration_service):
        """测试处理工具调用消息"""
        message = ToolCallMessage(
            request_id="test_req_id",
            conversation_id="test_conv_id",
            tool_calls=[
                ToolCallItem(
                    id="tool_123",
                    name="search",
                    arguments='{"query": "test"}',
                )
            ],
            meta={"ai_message_id": "ai_msg_123"},
        )

        orchestration_service.chunk_buffer.get_and_clear_ai_chunks = AsyncMock(return_value="Accumulated text")

        await orchestration_service._handle_tool_call(message)

        # 验证处理工具调用
        orchestration_service.storage.handle_tool_call.assert_called_once()

    @pytest.mark.asyncio
    async def test_handle_finish_message(self, orchestration_service):
        """测试处理完成消息"""
        message = FinishMessage(
            request_id="test_req_id",
            conversation_id="test_conv_id",
            meta={"ai_message_id": "ai_msg_123"},
        )

        orchestration_service.chunk_buffer.get_and_clear_ai_chunks = AsyncMock(return_value="Final response")

        await orchestration_service._handle_finish(message)

        # 验证保存消息
        orchestration_service.storage.save_message.assert_called_once_with(
            conversation_id="test_conv_id",
            message_id="ai_msg_123",
            role="assistant",
            content="Final response",
            message_type="finish",
        )

    @pytest.mark.asyncio
    async def test_handle_error_message(self, orchestration_service):
        """测试处理错误消息"""
        message = ErrorMessage(
            request_id="test_req_id",
            conversation_id="test_conv_id",
            error_code="TEST_ERROR",
            error_message="Test error message",
        )

        await orchestration_service._handle_error(message)

        # 验证转发错误消息
        orchestration_service.event_bus.send.assert_called_once()


class TestMessageOrchestrationServiceErrorHandling:
    """测试错误处理"""

    @pytest.mark.asyncio
    async def test_handle_user_input_exception(self, orchestration_service):
        """测试处理用户输入时发生异常"""
        message = UserInputMessage(
            request_id="test_req_id",
            conversation_id="test_conv_id",
            content="Hello",
            user_message_id="user_msg_123",
        )

        orchestration_service.storage.save_message.side_effect = Exception("Storage error")

        # 不应该抛出异常
        await orchestration_service._handle_user_input(message)

    @pytest.mark.asyncio
    async def test_handle_tool_call_exception(self, orchestration_service):
        """测试处理工具调用时发生异常"""
        message = ToolCallMessage(
            request_id="test_req_id",
            conversation_id="test_conv_id",
            tool_calls=[],
            meta={"ai_message_id": "ai_msg_123"},
        )

        orchestration_service.storage.handle_tool_call.side_effect = Exception("Handler error")

        # 不应该抛出异常
        await orchestration_service._handle_tool_call(message)


class TestMessageOrchestrationServiceIntegration:
    """测试集成场景"""

    @pytest.mark.asyncio
    async def test_full_user_input_flow(self, orchestration_service):
        """测试完整的用户输入流程"""
        message = UserInputMessage(
            request_id="test_req_id",
            conversation_id="test_conv_id",
            content="What is the weather?",
            user_message_id="user_msg_123",
        )

        with patch("app.application.services.orchestration.generate_uuid", return_value="ai_msg_123"):
            await orchestration_service._handle_user_input(message)

        # 验证流程：保存消息 -> 发送任务 -> 发送响应
        orchestration_service.storage.save_message.assert_called_once()
        assert orchestration_service.event_bus.send.call_count >= 2

    @pytest.mark.asyncio
    async def test_full_tool_execution_flow(self, orchestration_service):
        """测试完整的工具执行流程"""
        message = ToolExecutionMessage(
            request_id="test_req_id",
            conversation_id="test_conv_id",
            tool_calls=[
                ToolCallItem(
                    id="tool_123",
                    name="search",
                    arguments='{"query": "test"}',
                )
            ],
            meta={"ai_message_id": "ai_msg_123"},
        )

        orchestration_service.chunk_buffer.get_and_clear_ai_chunks = AsyncMock(return_value="Search result:")

        await orchestration_service._handle_tool_call(message)

        # 验证流程：获取分块 -> 处理工具调用 -> 发送工具执行 -> 发送响应
        orchestration_service.chunk_buffer.get_and_clear_ai_chunks.assert_called_once()
        orchestration_service.storage.handle_tool_call.assert_called_once()
        assert orchestration_service.event_bus.send.call_count >= 2
