"""
测试 Agent 服务
"""

import json
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.application.services.agent import AgentService
from app.application.schema.message import (
    AgentTaskMessage,
    TriggerType,
    AIChunkMessage,
    ToolCallMessage,
    ToolCallItem,
    FinishMessage,
    ErrorMessage,
)
from app.ai.schema import ToolCall
from app.ai.agents.base import BaseAgent
from app.ai.context.base import Context
from app.core.utils import generate_uuid


@pytest.fixture
def mock_event_bus():
    """Mock event bus"""
    event_bus = AsyncMock()
    consumer = AsyncMock()
    event_bus.create_consumer.return_value = consumer
    event_bus.send = AsyncMock()
    return event_bus


@pytest.fixture
def mock_distributed_lock():
    """Mock distributed lock"""
    lock = AsyncMock()
    lock.acquire = AsyncMock(return_value=True)
    lock.release = AsyncMock()
    return lock


@pytest.fixture
def mock_agent():
    """Mock agent"""
    agent = AsyncMock(spec=BaseAgent)

    async def mock_chat(*args, **kwargs):
        """Mock chat generator"""
        # Yield a text response
        response = MagicMock()
        response.type = "text"
        response.content = "Hello, world!"
        yield response

        # Yield tool calls
        response = MagicMock()
        response.type = "tool_calls"
        response.tool_calls = [
            ToolCall(
                id="call_123",
                name="search",
                arguments={"query": "test"}
            )
        ]
        yield response

        # Yield finish
        response = MagicMock()
        response.type = "finish"
        yield response

    agent.chat = mock_chat
    return agent


@pytest.fixture
def mock_context_builder():
    """Mock context builder"""
    context_builder = AsyncMock()
    context = MagicMock(spec=Context)
    context_builder.build = AsyncMock(return_value=context)
    return context_builder


@pytest.fixture
def agent_service(mock_event_bus, mock_distributed_lock):
    """Create agent service instance"""
    return AgentService(
        event_bus=mock_event_bus,
        distributed_lock=mock_distributed_lock,
        consumer_name="test_agent_service",
        lock_timeout=5.0
    )


class TestAgentServiceInitialization:
    """测试 AgentService 初始化"""

    def test_initialization_with_default_parameters(self, mock_event_bus, mock_distributed_lock):
        """测试使用默认参数初始化"""
        service = AgentService(
            event_bus=mock_event_bus,
            distributed_lock=mock_distributed_lock
        )

        assert service.event_bus == mock_event_bus
        assert service.distributed_lock == mock_distributed_lock
        assert service.consumer_name.startswith("agent_service_")
        assert service.lock_timeout == 3.0
        assert service._running is False
        mock_event_bus.create_consumer.assert_called_once()

    def test_initialization_with_custom_parameters(self, mock_event_bus, mock_distributed_lock):
        """测试使用自定义参数初始化"""
        service = AgentService(
            event_bus=mock_event_bus,
            distributed_lock=mock_distributed_lock,
            consumer_name="custom_agent_service",
            lock_timeout=10.0
        )

        assert service.consumer_name == "custom_agent_service"
        assert service.lock_timeout == 10.0

    def test_consumer_creation(self, mock_event_bus, mock_distributed_lock):
        """测试消费者创建"""
        service = AgentService(
            event_bus=mock_event_bus,
            distributed_lock=mock_distributed_lock,
            consumer_name="test_service"
        )

        mock_event_bus.create_consumer.assert_called_once_with(
            topic="task_stream",
            name="test_service"
        )


class TestAgentServiceLifecycle:
    """测试 AgentService 生命周期"""

    @pytest.mark.asyncio
    async def test_start_service(self, agent_service):
        """测试启动服务"""
        await agent_service.start()

        assert agent_service._running is True
        agent_service._consumer.start.assert_called_once_with(
            agent_service._process_message
        )

    @pytest.mark.asyncio
    async def test_start_service_when_already_running(self, agent_service):
        """测试服务已运行时再次启动"""
        agent_service._running = True

        await agent_service.start()

        # Should not call start again
        agent_service._consumer.start.assert_not_called()

    @pytest.mark.asyncio
    async def test_stop_service(self, agent_service):
        """测试停止服务"""
        agent_service._running = True

        await agent_service.stop()

        assert agent_service._running is False
        agent_service._consumer.stop.assert_called_once()


class TestAgentServiceMessageProcessing:
    """测试 AgentService 消息处理"""

    @pytest.mark.asyncio
    async def test_process_agent_task_message_success(
        self,
        agent_service,
        mock_agent,
        mock_context_builder
    ):
        """测试成功处理 AgentTaskMessage"""
        conversation_id = "test_conv_123"
        ai_message_id = generate_uuid()

        message = AgentTaskMessage(
            request_id=conversation_id,
            conversation_id=conversation_id,
            trigger_type=TriggerType.USER_INPUT,
            meta={
                "agent_name": "chat",
                "context_builder_name": "default",
                "ai_message_id": ai_message_id
            }
        )

        with patch('app.application.services.agent.AgentManager') as MockAgentManager, \
             patch('app.application.services.agent.ContextBuilderManager') as MockContextBuilder:

            MockAgentManager.get_agent = AsyncMock(return_value=mock_agent)
            MockContextBuilder.get_context_builder = AsyncMock(return_value=mock_context_builder)

            await agent_service._process_message(message)

            # Verify lock was acquired and released
            agent_service.distributed_lock.acquire.assert_called_once_with(
                conversation_id,
                agent_service.lock_timeout
            )
            agent_service.distributed_lock.release.assert_called_once_with(conversation_id)

            # Verify context builder was called
            mock_context_builder.build.assert_called_once_with(message)

            # Verify messages were sent to event bus
            assert agent_service.event_bus.send.call_count == 3

    @pytest.mark.asyncio
    async def test_process_message_skips_non_agent_task_message(self, agent_service):
        """测试跳过非 AgentTaskMessage 类型的消息"""
        from app.application.schema.message import UserInputMessage

        message = UserInputMessage(
            request_id="test_req",
            conversation_id="test_conv",
            content="Hello"
        )

        await agent_service._process_message(message)

        # Should not try to acquire lock or process
        agent_service.distributed_lock.acquire.assert_not_called()
        agent_service.event_bus.send.assert_not_called()

    @pytest.mark.asyncio
    async def test_process_message_when_lock_acquisition_fails(
        self,
        agent_service,
        mock_agent,
        mock_context_builder
    ):
        """测试锁获取失败时的处理"""
        agent_service.distributed_lock.acquire = AsyncMock(return_value=False)

        message = AgentTaskMessage(
            request_id="test_conv",
            conversation_id="test_conv",
            trigger_type=TriggerType.USER_INPUT,
            meta={
                "agent_name": "chat",
                "context_builder_name": "default",
                "ai_message_id": "ai_msg_123"
            }
        )

        with patch('app.application.services.agent.AgentManager') as MockAgentManager, \
             patch('app.application.services.agent.ContextBuilderManager') as MockContextBuilder:

            MockAgentManager.get_agent = AsyncMock(return_value=mock_agent)
            MockContextBuilder.get_context_builder = AsyncMock(return_value=mock_context_builder)

            await agent_service._process_message(message)

            # Should not process the message
            mock_context_builder.build.assert_not_called()
            agent_service.event_bus.send.assert_not_called()

    @pytest.mark.asyncio
    async def test_process_message_when_agent_not_found(self, agent_service):
        """测试 Agent 未找到时的错误处理"""
        message = AgentTaskMessage(
            request_id="test_conv",
            conversation_id="test_conv",
            trigger_type=TriggerType.USER_INPUT,
            meta={
                "agent_name": "nonexistent",
                "context_builder_name": "default",
                "ai_message_id": "ai_msg_123"
            }
        )

        with patch('app.application.services.agent.AgentManager') as MockAgentManager:
            MockAgentManager.get_agent = AsyncMock(return_value=None)

            await agent_service._process_message(message)

            # Should send error message
            agent_service.event_bus.send.assert_called_once()
            call_args = agent_service.event_bus.send.call_args
            assert call_args[0][0] == "evt_stream"
            assert isinstance(call_args[0][1], ErrorMessage)

    @pytest.mark.asyncio
    async def test_process_message_when_context_builder_not_found(self, agent_service):
        """测试 ContextBuilder 未找到时的错误处理"""
        message = AgentTaskMessage(
            request_id="test_conv",
            conversation_id="test_conv",
            trigger_type=TriggerType.USER_INPUT,
            meta={
                "agent_name": "chat",
                "context_builder_name": "nonexistent",
                "ai_message_id": "ai_msg_123"
            }
        )

        with patch('app.application.services.agent.AgentManager') as MockAgentManager, \
             patch('app.application.services.agent.ContextBuilderManager') as MockContextBuilder:

            mock_agent = AsyncMock(spec=BaseAgent)
            MockAgentManager.get_agent = AsyncMock(return_value=mock_agent)
            MockContextBuilder.get_context_builder = AsyncMock(return_value=None)

            await agent_service._process_message(message)

            # Should send error message
            agent_service.event_bus.send.assert_called_once()
            call_args = agent_service.event_bus.send.call_args
            assert call_args[0][0] == "evt_stream"
            assert isinstance(call_args[0][1], ErrorMessage)

    @pytest.mark.asyncio
    async def test_process_message_handles_exception(
        self,
        agent_service
    ):
        """测试处理过程中的异常处理"""
        message = AgentTaskMessage(
            request_id="test_conv",
            conversation_id="test_conv",
            trigger_type=TriggerType.USER_INPUT,
            meta={
                "agent_name": "chat",
                "context_builder_name": "default",
                "ai_message_id": "ai_msg_123"
            }
        )

        with patch('app.application.services.agent.AgentManager') as MockAgentManager:
            MockAgentManager.get_agent = AsyncMock(side_effect=Exception("Test error"))

            await agent_service._process_message(message)

            # Should send error message
            agent_service.event_bus.send.assert_called_once()
            call_args = agent_service.event_bus.send.call_args
            assert call_args[0][0] == "evt_stream"
            assert isinstance(call_args[0][1], ErrorMessage)

    @pytest.mark.asyncio
    async def test_lock_released_even_on_exception(
        self,
        agent_service
    ):
        """测试即使发生异常，锁也应被释放"""
        agent_service.distributed_lock.acquire = AsyncMock(return_value=True)

        message = AgentTaskMessage(
            request_id="test_conv",
            conversation_id="test_conv",
            trigger_type=TriggerType.USER_INPUT,
            meta={
                "agent_name": "chat",
                "context_builder_name": "default",
                "ai_message_id": "ai_msg_123"
            }
        )

        with patch('app.application.services.agent.AgentManager') as MockAgentManager:
            MockAgentManager.get_agent = AsyncMock(side_effect=Exception("Test error"))

            await agent_service._process_message(message)

            # Lock should still be released
            agent_service.distributed_lock.release.assert_called_once_with("test_conv")


class TestAgentServiceChatWithAgent:
    """测试 AgentService 与 Agent 对话"""

    @pytest.mark.asyncio
    async def test_chat_with_agent_sends_text_chunk(self, agent_service, mock_agent):
        """测试发送文本块"""
        async def mock_chat_response(*args, **kwargs):
            response = MagicMock()
            response.type = "text"
            response.content = "Hello, world!"
            yield response

        mock_agent.chat = mock_chat_response

        await agent_service._chat_with_agent(
            request_id="test_req",
            conversation_id="test_conv",
            meta={"ai_message_id": "ai_msg_123"},
            agent=mock_agent,
            context=MagicMock()
        )

        # Verify AI chunk was sent
        agent_service.event_bus.send.assert_called_once()
        call_args = agent_service.event_bus.send.call_args
        assert call_args[0][0] == "evt_stream"
        assert isinstance(call_args[0][1], AIChunkMessage)
        assert call_args[0][1].content == "Hello, world!"

    @pytest.mark.asyncio
    async def test_chat_with_agent_sends_tool_calls(self, agent_service, mock_agent):
        """测试发送工具调用"""
        async def mock_chat_response(*args, **kwargs):
            response = MagicMock()
            response.type = "tool_calls"
            response.tool_calls = [
                ToolCall(
                    id="call_123",
                    name="search",
                    arguments={"query": "test"}
                )
            ]
            yield response

        mock_agent.chat = mock_chat_response

        await agent_service._chat_with_agent(
            request_id="test_req",
            conversation_id="test_conv",
            meta={"ai_message_id": "ai_msg_123"},
            agent=mock_agent,
            context=MagicMock()
        )

        # Verify tool calls were sent
        agent_service.event_bus.send.assert_called_once()
        call_args = agent_service.event_bus.send.call_args
        assert call_args[0][0] == "evt_stream"
        assert isinstance(call_args[0][1], ToolCallMessage)
        assert len(call_args[0][1].tool_calls) == 1
        assert call_args[0][1].tool_calls[0].id == "call_123"

    @pytest.mark.asyncio
    async def test_chat_with_agent_sends_finish(self, agent_service, mock_agent):
        """测试发送完成消息"""
        async def mock_chat_response(*args, **kwargs):
            response = MagicMock()
            response.type = "finish"
            yield response

        mock_agent.chat = mock_chat_response

        await agent_service._chat_with_agent(
            request_id="test_req",
            conversation_id="test_conv",
            meta={"ai_message_id": "ai_msg_123"},
            agent=mock_agent,
            context=MagicMock()
        )

        # Verify finish message was sent
        agent_service.event_bus.send.assert_called_once()
        call_args = agent_service.event_bus.send.call_args
        assert call_args[0][0] == "evt_stream"
        assert isinstance(call_args[0][1], FinishMessage)

    @pytest.mark.asyncio
    async def test_chat_with_agent_handles_multiple_response_types(
        self,
        agent_service,
        mock_agent
    ):
        """测试处理多种响应类型"""
        async def mock_chat_response(*args, **kwargs):
            # Text
            response = MagicMock()
            response.type = "text"
            response.content = "Hello"
            yield response

            # Tool calls
            response = MagicMock()
            response.type = "tool_calls"
            response.tool_calls = [
                ToolCall(id="call_1", name="tool1", arguments={})
            ]
            yield response

            # More text
            response = MagicMock()
            response.type = "text"
            response.content = "World"
            yield response

            # Finish
            response = MagicMock()
            response.type = "finish"
            yield response

        mock_agent.chat = mock_chat_response

        await agent_service._chat_with_agent(
            request_id="test_req",
            conversation_id="test_conv",
            meta={"ai_message_id": "ai_msg_123"},
            agent=mock_agent,
            context=MagicMock()
        )

        # Should send 4 messages
        assert agent_service.event_bus.send.call_count == 4

    @pytest.mark.asyncio
    async def test_chat_with_agent_handles_exception(self, agent_service):
        """测试对话过程中的异常处理"""
        async def mock_chat_response(*args, **kwargs):
            raise Exception("Chat error")

        mock_agent = AsyncMock(spec=BaseAgent)
        mock_agent.chat = mock_chat_response

        await agent_service._chat_with_agent(
            request_id="test_req",
            conversation_id="test_conv",
            meta={"ai_message_id": "ai_msg_123"},
            agent=mock_agent,
            context=MagicMock()
        )

        # Should send error message
        agent_service.event_bus.send.assert_called_once()
        call_args = agent_service.event_bus.send.call_args
        assert call_args[0][0] == "evt_stream"
        assert isinstance(call_args[0][1], ErrorMessage)
        assert "Chat error" in call_args[0][1].error_message

    @pytest.mark.asyncio
    async def test_send_tool_calls_with_empty_list(self, agent_service):
        """测试发送空工具调用列表"""
        await agent_service._send_tool_calls(
            request_id="test_req",
            conversation_id="test_conv",
            meta={"ai_message_id": "ai_msg_123"},
            tool_calls=[]
        )

        # Should not send anything
        agent_service.event_bus.send.assert_not_called()


class TestAgentServiceErrorHandling:
    """测试 AgentService 错误处理"""

    @pytest.mark.asyncio
    async def test_send_error_message(self, agent_service):
        """测试发送错误消息"""
        await agent_service._send_error(
            request_id="test_req",
            conversation_id="test_conv",
            ai_message_id="ai_msg_123",
            error="Test error occurred"
        )

        agent_service.event_bus.send.assert_called_once()
        call_args = agent_service.event_bus.send.call_args
        assert call_args[0][0] == "evt_stream"
        error_msg = call_args[0][1]
        assert isinstance(error_msg, ErrorMessage)
        assert error_msg.request_id == "test_req"
        assert error_msg.conversation_id == "test_conv"
        assert "Test error occurred" in error_msg.error_message
        assert error_msg.meta["ai_message_id"] == "ai_msg_123"
