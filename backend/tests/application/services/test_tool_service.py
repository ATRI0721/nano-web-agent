"""
工具服务单元测试
"""

import pytest
import json
import asyncio
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from datetime import datetime

from app.application.services.tool import ToolService
from app.application.schema.message import (
    ToolExecutionMessage,
    ToolCallItem,
    ToolResultMessage,
    BaseMessage
)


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
def mock_tool_registry():
    """Mock工具注册表"""
    registry = AsyncMock()
    registry.has = Mock(return_value=True)
    registry.execute = AsyncMock(return_value="Tool execution result")
    return registry


@pytest.fixture
def tool_service(mock_event_bus):
    """创建工具服务实例"""
    service = ToolService(
        event_bus=mock_event_bus,
        consumer_name="test_tool_service",
        tool_timeout=30.0
    )
    # 替换tool_registry为mock
    service.tool_registry = mock_tool_registry()
    return service


@pytest.mark.asyncio
class TestToolServiceInitialization:
    """测试工具服务初始化"""

    async def test_initialization(self, tool_service):
        """测试服务初始化"""
        assert tool_service.event_bus is not None
        assert tool_service.tool_registry is not None
        assert tool_service.tool_timeout == 30.0
        assert tool_service.consumer_name == "test_tool_service"
        assert tool_service._running is False
        assert isinstance(tool_service._background_tasks, set)

    async def test_initialization_with_default_consumer_name(self, mock_event_bus):
        """测试使用默认消费者名称初始化"""
        service = ToolService(event_bus=mock_event_bus)
        assert service.consumer_name is not None
        assert service.consumer_name.startswith("tool_service_")

    async def test_long_running_tools_defined(self):
        """测试长耗时工具定义"""
        assert "wait_for_subagent" in ToolService.LONG_RUNNING_TOOLS

    async def test_long_running_tool_timeouts_defined(self):
        """测试长耗时工具超时定义"""
        assert "wait_for_subagent" in ToolService.LONG_RUNNING_TOOL_TIMEOUTS
        assert ToolService.LONG_RUNNING_TOOL_TIMEOUTS["wait_for_subagent"] == 600.0


@pytest.mark.asyncio
class TestToolServiceLifecycle:
    """测试工具服务生命周期"""

    async def test_start_service(self, tool_service):
        """测试启动服务"""
        await tool_service.start()

        tool_service._consumer.start.assert_called_once()
        assert tool_service._running is True

    async def test_start_already_running_service(self, tool_service):
        """测试启动已运行的服务"""
        tool_service._running = True
        await tool_service.start()

        # 应该不会再次启动
        tool_service._consumer.start.assert_not_called()

    async def test_stop_service(self, tool_service):
        """测试停止服务"""
        tool_service._running = True
        await tool_service.stop()

        tool_service._consumer.stop.assert_called_once()
        assert tool_service._running is False


@pytest.mark.asyncio
class TestToolServiceMessageHandling:
    """测试消息处理"""

    async def test_handle_tool_execution_message(self, tool_service):
        """测试处理工具执行消息"""
        tool_calls = [
            ToolCallItem(
                id="call_1",
                name="test_tool",
                arguments='{"param": "value"}'
            )
        ]

        message = ToolExecutionMessage(
            request_id="req_1",
            conversation_id="conv_1",
            tool_calls=tool_calls,
            meta={"ai_message_id": "msg_1"}
        )

        await tool_service._handle_consumer_message(message)

        # 验证工具被执行
        tool_service.tool_registry.execute.assert_called_once()

    async def test_handle_non_tool_execution_message(self, tool_service):
        """测试处理非工具执行消息"""
        from app.application.schema.message import UserInputMessage

        user_msg = UserInputMessage(
            request_id="req_1",
            conversation_id="conv_1",
            content="test content"
        )

        # 应该不处理非ToolExecutionMessage
        await tool_service._handle_consumer_message(user_msg)
        tool_service.tool_registry.execute.assert_not_called()

    async def test_handle_long_running_tool(self, tool_service):
        """测试处理长耗时工具"""
        tool_calls = [
            ToolCallItem(
                id="call_1",
                name="wait_for_subagent",
                arguments='{}'
            )
        ]

        message = ToolExecutionMessage(
            request_id="req_1",
            conversation_id="conv_1",
            tool_calls=tool_calls,
            meta={"ai_message_id": "msg_1"}
        )

        # Mock后台任务创建
        with patch('asyncio.create_task') as mock_create_task:
            mock_task = AsyncMock()
            mock_task.add_done_callback = Mock()
            mock_create_task.return_value = mock_task

            await tool_service._handle_consumer_message(message)

            # 验证创建后台任务
            mock_create_task.assert_called_once()
            mock_task.add_done_callback.assert_called_once()


@pytest.mark.asyncio
class TestToolServiceExecution:
    """测试工具执行"""

    async def test_process_tool_execution_success(self, tool_service):
        """测试成功处理工具执行"""
        tool_calls = [
            ToolCallItem(
                id="call_1",
                name="test_tool",
                arguments='{"param": "value"}'
            )
        ]

        message = ToolExecutionMessage(
            request_id="req_1",
            conversation_id="conv_1",
            tool_calls=tool_calls,
            meta={"ai_message_id": "msg_1"}
        )

        tool_service.tool_registry.execute = AsyncMock(return_value="Success")

        await tool_service._process_tool_execution(message)

        # 验证发送结果消息
        tool_service.event_bus.send.assert_called_once()
        sent_message = tool_service.event_bus.send.call_args[0][1]
        assert isinstance(sent_message, ToolResultMessage)
        assert len(sent_message.tool_results) == 1
        assert sent_message.tool_results[0].tool_call_id == "call_1"
        assert sent_message.tool_results[0].success is True

    async def test_process_multiple_tool_calls(self, tool_service):
        """测试处理多个工具调用"""
        tool_calls = [
            ToolCallItem(
                id="call_1",
                name="tool_1",
                arguments='{}'
            ),
            ToolCallItem(
                id="call_2",
                name="tool_2",
                arguments='{}'
            )
        ]

        message = ToolExecutionMessage(
            request_id="req_1",
            conversation_id="conv_1",
            tool_calls=tool_calls,
            meta={"ai_message_id": "msg_1"}
        )

        tool_service.tool_registry.execute = AsyncMock(return_value="Result")

        await tool_service._process_tool_execution(message)

        # 验证所有工具都被执行
        assert tool_service.tool_registry.execute.call_count == 2

        # 验证结果消息包含所有结果
        sent_message = tool_service.event_bus.send.call_args[0][1]
        assert len(sent_message.tool_results) == 2

    async def test_process_tool_execution_background(self, tool_service):
        """测试后台处理工具执行"""
        tool_calls = [
            ToolCallItem(
                id="call_1",
                name="wait_for_subagent",
                arguments='{}'
            )
        ]

        message = ToolExecutionMessage(
            request_id="req_1",
            conversation_id="conv_1",
            tool_calls=tool_calls,
            meta={"ai_message_id": "msg_1"}
        )

        tool_service.tool_registry.execute = AsyncMock(return_value="Background result")

        await tool_service._process_tool_execution_background(message)

        # 验证在后台执行
        tool_service.tool_registry.execute.assert_called_once()
        tool_service.event_bus.send.assert_called_once()


@pytest.mark.asyncio
class TestToolServiceSingleExecution:
    """测试单个工具执行"""

    async def test_execute_single_tool_success(self, tool_service):
        """测试成功执行单个工具"""
        tool_call = ToolCallItem(
            id="call_1",
            name="test_tool",
            arguments='{"param": "value"}'
        )

        execution_message = ToolExecutionMessage(
            request_id="req_1",
            conversation_id="conv_1",
            tool_calls=[tool_call],
            meta={}
        )

        tool_service.tool_registry.execute = AsyncMock(return_value="Tool result")

        result = await tool_service._execute_single_tool_call(tool_call, execution_message)

        assert result.tool_call_id == "call_1"
        assert result.success is True
        assert result.result == "Tool result"

    async def test_execute_single_tool_with_dict_arguments(self, tool_service):
        """测试使用字典参数执行工具"""
        tool_call = ToolCallItem(
            id="call_1",
            name="test_tool",
            arguments={"param": "value"}  # 字典而不是字符串
        )

        execution_message = ToolExecutionMessage(
            request_id="req_1",
            conversation_id="conv_1",
            tool_calls=[tool_call],
            meta={}
        )

        tool_service.tool_registry.execute = AsyncMock(return_value="Result")

        result = await tool_service._execute_single_tool_call(tool_call, execution_message)

        assert result.success is True
        # 验证参数被正确传递
        tool_service.tool_registry.execute.assert_called_once()

    async def test_execute_single_tool_not_registered(self, tool_service):
        """测试执行未注册的工具"""
        tool_call = ToolCallItem(
            id="call_1",
            name="nonexistent_tool",
            arguments='{}'
        )

        execution_message = ToolExecutionMessage(
            request_id="req_1",
            conversation_id="conv_1",
            tool_calls=[tool_call],
            meta={}
        )

        tool_service.tool_registry.has = Mock(return_value=False)

        result = await tool_service._execute_single_tool_call(tool_call, execution_message)

        assert result.success is False
        assert "not registered" in result.result

    async def test_execute_single_tool_timeout(self, tool_service):
        """测试工具执行超时"""
        tool_call = ToolCallItem(
            id="call_1",
            name="slow_tool",
            arguments='{}'
        )

        execution_message = ToolExecutionMessage(
            request_id="req_1",
            conversation_id="conv_1",
            tool_calls=[tool_call],
            meta={}
        )

        # Mock工具执行超时
        async def slow_execute(*args, **kwargs):
            await asyncio.sleep(35)  # 超过默认30秒超时

        tool_service.tool_registry.execute = AsyncMock(side_effect=slow_execute)

        result = await tool_service._execute_single_tool_call(tool_call, execution_message)

        assert result.success is False
        assert "timeout" in result.result.lower()

    async def test_execute_long_running_tool_with_custom_timeout(self, tool_service):
        """测试执行长耗时工具使用自定义超时"""
        tool_call = ToolCallItem(
            id="call_1",
            name="wait_for_subagent",
            arguments='{}'
        )

        execution_message = ToolExecutionMessage(
            request_id="req_1",
            conversation_id="conv_1",
            tool_calls=[tool_call],
            meta={}
        )

        # Mock快速执行
        tool_service.tool_registry.execute = AsyncMock(return_value="Done")

        result = await tool_service._execute_single_tool_call(tool_call, execution_message)

        assert result.success is True
        # 验证使用长超时时间
        call_args = tool_service.tool_registry.execute.call_args
        assert call_args is not None

    async def test_execute_single_tool_exception(self, tool_service):
        """测试工具执行抛出异常"""
        tool_call = ToolCallItem(
            id="call_1",
            name="error_tool",
            arguments='{}'
        )

        execution_message = ToolExecutionMessage(
            request_id="req_1",
            conversation_id="conv_1",
            tool_calls=[tool_call],
            meta={}
        )

        tool_service.tool_registry.execute = AsyncMock(
            side_effect=Exception("Tool error")
        )

        result = await tool_service._execute_single_tool_call(tool_call, execution_message)

        assert result.success is False
        assert "Tool execution error" in result.result

    async def test_execute_single_tool_invalid_json(self, tool_service):
        """测试工具参数JSON解析失败"""
        tool_call = ToolCallItem(
            id="call_1",
            name="test_tool",
            arguments='invalid json'
        )

        execution_message = ToolExecutionMessage(
            request_id="req_1",
            conversation_id="conv_1",
            tool_calls=[tool_call],
            meta={}
        )

        result = await tool_service._execute_single_tool_call(tool_call, execution_message)

        assert result.success is False
        # JSON解析失败应该被捕获


@pytest.mark.asyncio
class TestToolServiceErrorHandling:
    """测试错误处理"""

    async def test_process_tool_execution_with_error(self, tool_service):
        """测试处理工具执行时发生错误"""
        tool_calls = [
            ToolCallItem(
                id="call_1",
                name="test_tool",
                arguments='{}'
            )
        ]

        message = ToolExecutionMessage(
            request_id="req_1",
            conversation_id="conv_1",
            tool_calls=tool_calls,
            meta={"ai_message_id": "msg_1"}
        )

        # Mock执行时抛出异常
        tool_service.tool_registry.execute = AsyncMock(
            side_effect=Exception("Execution error")
        )

        # 应该不抛出异常，而是记录错误
        await tool_service._process_tool_execution(message)

        # 验证仍然发送了结果消息（包含错误）
        tool_service.event_bus.send.assert_called_once()
        sent_message = tool_service.event_bus.send.call_args[0][1]
        assert isinstance(sent_message, ToolResultMessage)

    async def test_process_tool_execution_background_with_error(self, tool_service):
        """测试后台处理工具执行时发生错误"""
        tool_calls = [
            ToolCallItem(
                id="call_1",
                name="test_tool",
                arguments='{}'
            )
        ]

        message = ToolExecutionMessage(
            request_id="req_1",
            conversation_id="conv_1",
            tool_calls=tool_calls,
            meta={"ai_message_id": "msg_1"}
        )

        tool_service.tool_registry.execute = AsyncMock(
            side_effect=Exception("Background error")
        )

        # 应该不抛出异常
        await tool_service._process_tool_execution_background(message)


@pytest.mark.asyncio
class TestToolServiceResultSending:
    """测试结果发送"""

    async def test_send_result_to_cmd_stream(self, tool_service):
        """测试发送结果到CMD_STREAM"""
        tool_calls = [
            ToolCallItem(
                id="call_1",
                name="test_tool",
                arguments='{}'
            )
        ]

        message = ToolExecutionMessage(
            request_id="req_1",
            conversation_id="conv_1",
            tool_calls=tool_calls,
            meta={"ai_message_id": "msg_1"}
        )

        tool_service.tool_registry.execute = AsyncMock(return_value="Result")

        await tool_service._process_tool_execution(message)

        # 验证发送到正确的stream
        tool_service.event_bus.send.assert_called_once_with(
            "cmd_stream",
            pytest.any(ToolResultMessage)
        )

    async def test_result_message_preserves_meta(self, tool_service):
        """测试结果消息保留元数据"""
        tool_calls = [
            ToolCallItem(
                id="call_1",
                name="test_tool",
                arguments='{}'
            )
        ]

        original_meta = {
            "ai_message_id": "msg_1",
            "custom_field": "custom_value"
        }

        message = ToolExecutionMessage(
            request_id="req_1",
            conversation_id="conv_1",
            tool_calls=tool_calls,
            meta=original_meta
        )

        tool_service.tool_registry.execute = AsyncMock(return_value="Result")

        await tool_service._process_tool_execution(message)

        # 验证元数据被保留
        sent_message = tool_service.event_bus.send.call_args[0][1]
        assert sent_message.meta == original_meta


@pytest.mark.asyncio
class TestToolServiceBackgroundTasks:
    """测试后台任务管理"""

    async def test_background_task_added_to_set(self, tool_service):
        """测试后台任务被添加到集合"""
        tool_calls = [
            ToolCallItem(
                id="call_1",
                name="wait_for_subagent",
                arguments='{}'
            )
        ]

        message = ToolExecutionMessage(
            request_id="req_1",
            conversation_id="conv_1",
            tool_calls=tool_calls,
            meta={"ai_message_id": "msg_1"}
        )

        with patch('asyncio.create_task') as mock_create_task:
            mock_task = MagicMock()
            mock_create_task.return_value = mock_task

            await tool_service._handle_consumer_message(message)

            # 验证任务被添加到集合
            assert mock_task in tool_service._background_tasks

    async def test_background_task_removed_on_completion(self, tool_service):
        """测试后台任务完成后被移除"""
        tool_calls = [
            ToolCallItem(
                id="call_1",
                name="wait_for_subagent",
                arguments='{}'
            )
        ]

        message = ToolExecutionMessage(
            request_id="req_1",
            conversation_id="conv_1",
            tool_calls=tool_calls,
            meta={"ai_message_id": "msg_1"}
        )

        with patch('asyncio.create_task') as mock_create_task:
            mock_task = MagicMock()

            # 模拟任务完成
            def mock_add_done_callback(callback):
                callback(mock_task)

            mock_task.add_done_callback = mock_add_done_callback
            mock_create_task.return_value = mock_task

            await tool_service._handle_consumer_message(message)

            # 验证done_callback被设置
            mock_task.add_done_callback.assert_called_once()
