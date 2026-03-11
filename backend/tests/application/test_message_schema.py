"""
测试 app.application.schema.message 模块
覆盖所有消息类型的创建、序列化、验证和注册功能
"""

import pytest
import json
import time
from typing import Dict, Any
from pydantic import ValidationError

from app.application.schema.message import (
    BaseMessage,
    UserInputMessage,
    ToolResultMessage,
    AIChunkMessage,
    ToolCallMessage,
    FinishMessage,
    ErrorMessage,
    AgentTaskMessage,
    ToolExecutionMessage,
    MessageType,
    TriggerType,
    ToolResultItem,
    ToolCallItem,
    MessageTypeRegistry,
    register_message,
)


class TestMessageType:
    """测试 MessageType 枚举"""

    def test_message_type_values(self):
        """测试所有消息类型枚举值"""
        assert MessageType.USER_INPUT.value == "user_input"
        assert MessageType.TOOL_RESULT.value == "tool_result"
        assert MessageType.AI_CHUNK.value == "ai_chunk"
        assert MessageType.TOOL_CALL.value == "tool_call"
        assert MessageType.FINISH.value == "finish"
        assert MessageType.ERROR.value == "error"
        assert MessageType.AGENT_TASK.value == "agent_task"
        assert MessageType.TOOL_EXECUTION.value == "tool_execution"

    def test_message_type_is_string_enum(self):
        """测试 MessageType 是字符串枚举"""
        assert issubclass(MessageType, str)
        assert str(MessageType.USER_INPUT) == "user_input"


class TestTriggerType:
    """测试 TriggerType 枚举"""

    def test_trigger_type_values(self):
        """测试所有触发类型枚举值"""
        assert TriggerType.USER_INPUT.value == "user_input"
        assert TriggerType.TOOL_RESULT.value == "tool_result"
        assert TriggerType.SCHEDULED_TASK.value == "scheduled_task"

    def test_trigger_type_is_string_enum(self):
        """测试 TriggerType 是字符串枚举"""
        assert issubclass(TriggerType, str)
        assert str(TriggerType.USER_INPUT) == "user_input"


class TestBaseMessage:
    """测试 BaseMessage 基础消息模型"""

    @pytest.fixture
    def base_message_data(self):
        """基础消息数据 fixture"""
        return {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "type": "base",
            "meta": {"key": "value"}
        }

    def test_create_base_message(self, base_message_data):
        """测试创建基础消息"""
        msg = BaseMessage(**base_message_data)
        assert msg.request_id == "req-123"
        assert msg.conversation_id == "conv-456"
        assert msg.type == "base"
        assert msg.meta == {"key": "value"}
        assert isinstance(msg.timestamp, float)

    def test_base_message_meta_validator_with_dict(self, base_message_data):
        """测试 meta 字段验证 - 字典输入"""
        msg = BaseMessage(**base_message_data)
        assert msg.meta == {"key": "value"}

    def test_base_message_meta_validator_with_empty_string(self, base_message_data):
        """测试 meta 字段验证 - 空字符串"""
        base_message_data["meta"] = ""
        msg = BaseMessage(**base_message_data)
        assert msg.meta == {}

    def test_base_message_meta_validator_with_null_string(self, base_message_data):
        """测试 meta 字段验证 - 'null' 字符串"""
        base_message_data["meta"] = "null"
        msg = BaseMessage(**base_message_data)
        assert msg.meta == {}

    def test_base_message_meta_validator_with_invalid_json(self, base_message_data):
        """测试 meta 字段验证 - 无效 JSON 字符串"""
        base_message_data["meta"] = "{invalid json}"
        msg = BaseMessage(**base_message_data)
        assert msg.meta == {}

    def test_base_message_meta_validator_with_valid_json(self, base_message_data):
        """测试 meta 字段验证 - 有效 JSON 字符串"""
        base_message_data["meta"] = '{"key": "value", "number": 123}'
        msg = BaseMessage(**base_message_data)
        assert msg.meta == {"key": "value", "number": 123}

    def test_base_message_meta_validator_with_none(self, base_message_data):
        """测试 meta 字段验证 - None 值"""
        base_message_data["meta"] = None
        msg = BaseMessage(**base_message_data)
        assert msg.meta == {}

    def test_base_message_timestamp_default_factory(self, base_message_data):
        """测试时间戳默认工厂"""
        msg1 = BaseMessage(**base_message_data)
        time.sleep(0.01)
        msg2 = BaseMessage(**base_message_data)
        assert msg2.timestamp > msg1.timestamp

    def test_base_message_get_message_type_raises(self, base_message_data):
        """测试 BaseMessage.get_message_type 抛出异常"""
        msg = BaseMessage(**base_message_data)
        with pytest.raises(NotImplementedError):
            msg.get_message_type()


class TestUserInputMessage:
    """测试 UserInputMessage 用户输入消息"""

    @pytest.fixture
    def user_input_data(self):
        """用户输入消息数据 fixture"""
        return {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "content": "Hello, AI!",
            "user_message_id": "msg-789"
        }

    def test_create_user_input_message(self, user_input_data):
        """测试创建用户输入消息"""
        msg = UserInputMessage(**user_input_data)
        assert msg.type == "user_input"
        assert msg.content == "Hello, AI!"
        assert msg.user_message_id == "msg-789"

    def test_user_input_message_default_user_message_id(self):
        """测试 user_message_id 默认值"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "content": "Hello"
        }
        msg = UserInputMessage(**data)
        assert msg.user_message_id == ""

    def test_user_input_message_get_message_type(self, user_input_data):
        """测试 get_message_type 方法"""
        msg = UserInputMessage(**user_input_data)
        assert msg.get_message_type() == MessageType.USER_INPUT.value

    def test_user_input_message_serialization(self, user_input_data):
        """测试序列化"""
        msg = UserInputMessage(**user_input_data)
        data = msg.model_dump()
        assert data["type"] == "user_input"
        assert data["content"] == "Hello, AI!"
        assert "timestamp" in data


class TestToolResultItem:
    """测试 ToolResultItem 工具结果项"""

    @pytest.fixture
    def tool_result_data(self):
        """工具结果数据 fixture"""
        return {
            "tool_call_id": "call-123",
            "success": True,
            "result": "Execution successful"
        }

    def test_create_tool_result_item(self, tool_result_data):
        """测试创建工具结果项"""
        item = ToolResultItem(**tool_result_data)
        assert item.tool_call_id == "call-123"
        assert item.success is True
        assert item.result == "Execution successful"

    def test_tool_result_item_default_success(self):
        """测试 success 默认值"""
        data = {
            "tool_call_id": "call-123",
            "result": "Result"
        }
        item = ToolResultItem(**data)
        assert item.success is True

    def test_tool_result_item_validate_result_with_none(self):
        """测试 result 字段验证 - None 值"""
        data = {
            "tool_call_id": "call-123",
            "result": None
        }
        item = ToolResultItem(**data)
        assert item.result == ""

    def test_tool_result_item_validate_result_with_null_string(self):
        """测试 result 字段验证 - 'null' 字符串"""
        data = {
            "tool_call_id": "call-123",
            "result": "null"
        }
        item = ToolResultItem(**data)
        assert item.result == ""

    def test_tool_result_item_validate_result_with_number(self):
        """测试 result 字段验证 - 数字转换为字符串"""
        data = {
            "tool_call_id": "call-123",
            "result": 12345
        }
        item = ToolResultItem(**data)
        assert item.result == "12345"

    def test_tool_result_item_validate_result_with_dict(self):
        """测试 result 字段验证 - 字典转换为字符串"""
        data = {
            "tool_call_id": "call-123",
            "result": {"key": "value"}
        }
        item = ToolResultItem(**data)
        assert item.result == "{'key': 'value'}"


class TestToolResultMessage:
    """测试 ToolResultMessage 工具结果消息"""

    @pytest.fixture
    def tool_result_message_data(self):
        """工具结果消息数据 fixture"""
        return {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "tool_results": [
                {
                    "tool_call_id": "call-1",
                    "success": True,
                    "result": "Success"
                },
                {
                    "tool_call_id": "call-2",
                    "success": False,
                    "result": "Error occurred"
                }
            ]
        }

    def test_create_tool_result_message(self, tool_result_message_data):
        """测试创建工具结果消息"""
        msg = ToolResultMessage(**tool_result_message_data)
        assert msg.type == "tool_result"
        assert len(msg.tool_results) == 2
        assert msg.tool_results[0].tool_call_id == "call-1"
        assert msg.tool_results[1].success is False

    def test_tool_result_message_validate_tool_results_with_string(self):
        """测试 tool_results 字符串验证 - JSON 字符串"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "tool_results": json.dumps([
                {"tool_call_id": "call-1", "success": True, "result": "Success"}
            ])
        }
        msg = ToolResultMessage(**data)
        assert len(msg.tool_results) == 1
        assert msg.tool_results[0].tool_call_id == "call-1"

    def test_tool_result_message_get_message_type(self, tool_result_message_data):
        """测试 get_message_type 方法"""
        msg = ToolResultMessage(**tool_result_message_data)
        assert msg.get_message_type() == MessageType.TOOL_RESULT.value


class TestAIChunkMessage:
    """测试 AIChunkMessage AI 流式输出消息"""

    @pytest.fixture
    def ai_chunk_data(self):
        """AI 块消息数据 fixture"""
        return {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "content": "Hello",
            "chunk_index": 0
        }

    def test_create_ai_chunk_message(self, ai_chunk_data):
        """测试创建 AI 块消息"""
        msg = AIChunkMessage(**ai_chunk_data)
        assert msg.type == "ai_chunk"
        assert msg.content == "Hello"
        assert msg.chunk_index == 0

    def test_ai_chunk_message_default_values(self):
        """测试默认值"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456"
        }
        msg = AIChunkMessage(**data)
        assert msg.content is None
        assert msg.chunk_index == 0

    def test_ai_chunk_message_with_none_content(self):
        """测试 content 为 None"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "content": None
        }
        msg = AIChunkMessage(**data)
        assert msg.content is None

    def test_ai_chunk_message_get_message_type(self, ai_chunk_data):
        """测试 get_message_type 方法"""
        msg = AIChunkMessage(**ai_chunk_data)
        assert msg.get_message_type() == MessageType.AI_CHUNK.value


class TestToolCallItem:
    """测试 ToolCallItem 工具调用项"""

    @pytest.fixture
    def tool_call_item_data(self):
        """工具调用项数据 fixture"""
        return {
            "id": "call-123",
            "name": "web_search",
            "arguments": '{"query": "test"}'
        }

    def test_create_tool_call_item(self, tool_call_item_data):
        """测试创建工具调用项"""
        item = ToolCallItem(**tool_call_item_data)
        assert item.id == "call-123"
        assert item.name == "web_search"
        assert item.arguments == '{"query": "test"}'

    def test_tool_call_item_required_fields(self):
        """测试必填字段"""
        with pytest.raises(ValidationError):
            ToolCallItem(id="call-123", name="test")
        # arguments 是必填的
        with pytest.raises(ValidationError):
            ToolCallItem(id="call-123", arguments='{}')


class TestToolCallMessage:
    """测试 ToolCallMessage 工具调用消息"""

    @pytest.fixture
    def tool_call_message_data(self):
        """工具调用消息数据 fixture"""
        return {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "tool_calls": [
                {
                    "id": "call-1",
                    "name": "web_search",
                    "arguments": '{"query": "test"}'
                },
                {
                    "id": "call-2",
                    "name": "calculator",
                    "arguments": '{"expression": "1+1"}'
                }
            ]
        }

    def test_create_tool_call_message(self, tool_call_message_data):
        """测试创建工具调用消息"""
        msg = ToolCallMessage(**tool_call_message_data)
        assert msg.type == "tool_call"
        assert len(msg.tool_calls) == 2
        assert msg.tool_calls[0].name == "web_search"
        assert msg.tool_calls[1].name == "calculator"

    def test_tool_call_message_validate_tool_calls_with_string(self):
        """测试 tool_calls 字符串验证 - JSON 字符串"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "tool_calls": json.dumps([
                {"id": "call-1", "name": "test", "arguments": '{}'}
            ])
        }
        msg = ToolCallMessage(**data)
        assert len(msg.tool_calls) == 1
        assert msg.tool_calls[0].name == "test"

    def test_tool_call_message_get_message_type(self, tool_call_message_data):
        """测试 get_message_type 方法"""
        msg = ToolCallMessage(**tool_call_message_data)
        assert msg.get_message_type() == MessageType.TOOL_CALL.value


class TestFinishMessage:
    """测试 FinishMessage 完成消息"""

    @pytest.fixture
    def finish_message_data(self):
        """完成消息数据 fixture"""
        return {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "reason": "complete"
        }

    def test_create_finish_message(self, finish_message_data):
        """测试创建完成消息"""
        msg = FinishMessage(**finish_message_data)
        assert msg.type == "finish"
        assert msg.reason == "complete"

    def test_finish_message_default_reason(self):
        """测试 reason 默认值"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456"
        }
        msg = FinishMessage(**data)
        assert msg.reason == "complete"

    def test_finish_message_get_message_type(self, finish_message_data):
        """测试 get_message_type 方法"""
        msg = FinishMessage(**finish_message_data)
        assert msg.get_message_type() == MessageType.FINISH.value


class TestErrorMessage:
    """测试 ErrorMessage 错误消息"""

    @pytest.fixture
    def error_message_data(self):
        """错误消息数据 fixture"""
        return {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "error_code": "validation_error",
            "error_message": "Invalid input"
        }

    def test_create_error_message(self, error_message_data):
        """测试创建错误消息"""
        msg = ErrorMessage(**error_message_data)
        assert msg.type == "error"
        assert msg.error_code == "validation_error"
        assert msg.error_message == "Invalid input"

    def test_error_message_default_values(self):
        """测试默认值"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456"
        }
        msg = ErrorMessage(**data)
        assert msg.error_code == "unknown"
        assert msg.error_message == ""

    def test_error_message_validate_error_code_with_none(self):
        """测试 error_code 验证 - None 值"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "error_code": None
        }
        msg = ErrorMessage(**data)
        assert msg.error_code == "unknown"

    def test_error_message_validate_error_code_with_null_string(self):
        """测试 error_code 验证 - 'null' 字符串"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "error_code": "null"
        }
        msg = ErrorMessage(**data)
        assert msg.error_code == "unknown"

    def test_error_message_validate_error_code_with_none_string(self):
        """测试 error_code 验证 - 'None' 字符串"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "error_code": "None"
        }
        msg = ErrorMessage(**data)
        assert msg.error_code == "unknown"

    def test_error_message_validate_error_code_with_empty_string(self):
        """测试 error_code 验证 - 空字符串"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "error_code": ""
        }
        msg = ErrorMessage(**data)
        assert msg.error_code == "unknown"

    def test_error_message_validate_error_code_with_number(self):
        """测试 error_code 验证 - 数字转换为字符串"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "error_code": 404
        }
        msg = ErrorMessage(**data)
        assert msg.error_code == "404"

    def test_error_message_validate_error_message_with_none(self):
        """测试 error_message 验证 - None 值"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "error_message": None
        }
        msg = ErrorMessage(**data)
        assert msg.error_message == ""

    def test_error_message_validate_error_message_with_null_string(self):
        """测试 error_message 验证 - 'null' 字符串"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "error_message": "null"
        }
        msg = ErrorMessage(**data)
        assert msg.error_message == ""

    def test_error_message_validate_error_message_with_none_string(self):
        """测试 error_message 验证 - 'None' 字符串"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "error_message": "None"
        }
        msg = ErrorMessage(**data)
        assert msg.error_message == ""

    def test_error_message_validate_error_message_with_number(self):
        """测试 error_message 验证 - 数字转换为字符串"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "error_message": 404
        }
        msg = ErrorMessage(**data)
        assert msg.error_message == "404"

    def test_error_message_get_message_type(self, error_message_data):
        """测试 get_message_type 方法"""
        msg = ErrorMessage(**error_message_data)
        assert msg.get_message_type() == MessageType.ERROR.value


class TestAgentTaskMessage:
    """测试 AgentTaskMessage Agent 任务消息"""

    @pytest.fixture
    def agent_task_data(self):
        """Agent 任务数据 fixture"""
        return {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "trigger_type": TriggerType.USER_INPUT
        }

    def test_create_agent_task_message(self, agent_task_data):
        """测试创建 Agent 任务消息"""
        msg = AgentTaskMessage(**agent_task_data)
        assert msg.type == "agent_task"
        assert msg.trigger_type == TriggerType.USER_INPUT

    def test_agent_task_message_with_different_trigger_types(self):
        """测试不同的触发类型"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456"
        }
        msg1 = AgentTaskMessage(**data, trigger_type=TriggerType.USER_INPUT)
        msg2 = AgentTaskMessage(**data, trigger_type=TriggerType.TOOL_RESULT)
        msg3 = AgentTaskMessage(**data, trigger_type=TriggerType.SCHEDULED_TASK)
        assert msg1.trigger_type == TriggerType.USER_INPUT
        assert msg2.trigger_type == TriggerType.TOOL_RESULT
        assert msg3.trigger_type == TriggerType.SCHEDULED_TASK

    def test_agent_task_message_get_message_type(self, agent_task_data):
        """测试 get_message_type 方法"""
        msg = AgentTaskMessage(**agent_task_data)
        assert msg.get_message_type() == MessageType.AGENT_TASK.value


class TestToolExecutionMessage:
    """测试 ToolExecutionMessage 工具执行消息"""

    @pytest.fixture
    def tool_execution_data(self):
        """工具执行数据 fixture"""
        return {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "tool_calls": [
                {
                    "id": "call-1",
                    "name": "web_search",
                    "arguments": '{"query": "test"}'
                }
            ]
        }

    def test_create_tool_execution_message(self, tool_execution_data):
        """测试创建工具执行消息"""
        msg = ToolExecutionMessage(**tool_execution_data)
        assert msg.type == "tool_execution"
        assert len(msg.tool_calls) == 1
        assert msg.tool_calls[0].name == "web_search"

    def test_tool_execution_message_validate_tool_calls_with_string(self):
        """测试 tool_calls 字符串验证 - JSON 字符串"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "tool_calls": json.dumps([
                {"id": "call-1", "name": "test", "arguments": '{}'}
            ])
        }
        msg = ToolExecutionMessage(**data)
        assert len(msg.tool_calls) == 1
        assert msg.tool_calls[0].name == "test"

    def test_tool_execution_message_get_message_type(self, tool_execution_data):
        """测试 get_message_type 方法"""
        msg = ToolExecutionMessage(**tool_execution_data)
        assert msg.get_message_type() == MessageType.TOOL_EXECUTION.value


class TestMessageTypeRegistry:
    """测试 MessageTypeRegistry 消息类型注册表"""

    def test_registry_is_initialized(self):
        """测试注册表已初始化所有消息类型"""
        registry = MessageTypeRegistry._registry
        assert MessageType.USER_INPUT.value in registry
        assert MessageType.TOOL_RESULT.value in registry
        assert MessageType.AI_CHUNK.value in registry
        assert MessageType.TOOL_CALL.value in registry
        assert MessageType.FINISH.value in registry
        assert MessageType.ERROR.value in registry
        assert MessageType.AGENT_TASK.value in registry
        assert MessageType.TOOL_EXECUTION.value in registry

    def test_register_method(self):
        """测试 register 方法"""
        # 创建一个测试消息类
        class TestMessage(BaseMessage):
            type: Literal["test"] = "test"

            @classmethod
            def get_message_type(cls):
                return "test"

        # 注册
        MessageTypeRegistry.register(TestMessage)
        assert MessageTypeRegistry.get_class("test") == TestMessage

    def test_get_class_method(self):
        """测试 get_class 方法"""
        assert MessageTypeRegistry.get_class(MessageType.USER_INPUT.value) == UserInputMessage
        assert MessageTypeRegistry.get_class(MessageType.TOOL_RESULT.value) == ToolResultMessage
        assert MessageTypeRegistry.get_class(MessageType.AI_CHUNK.value) == AIChunkMessage
        assert MessageTypeRegistry.get_class(MessageType.TOOL_CALL.value) == ToolCallMessage
        assert MessageTypeRegistry.get_class(MessageType.FINISH.value) == FinishMessage
        assert MessageTypeRegistry.get_class(MessageType.ERROR.value) == ErrorMessage
        assert MessageTypeRegistry.get_class(MessageType.AGENT_TASK.value) == AgentTaskMessage
        assert MessageTypeRegistry.get_class(MessageType.TOOL_EXECUTION.value) == ToolExecutionMessage

    def test_get_class_with_unknown_type(self):
        """测试 get_class 方法 - 未知类型"""
        assert MessageTypeRegistry.get_class("unknown_type") is None

    def test_parse_message_user_input(self):
        """测试解析用户输入消息"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "type": "user_input",
            "content": "Hello, AI!",
            "user_message_id": "msg-789"
        }
        msg = MessageTypeRegistry.parse_message(data)
        assert isinstance(msg, UserInputMessage)
        assert msg.content == "Hello, AI!"
        assert msg.user_message_id == "msg-789"

    def test_parse_message_tool_result(self):
        """测试解析工具结果消息"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "type": "tool_result",
            "tool_results": [
                {"tool_call_id": "call-1", "success": True, "result": "Success"}
            ]
        }
        msg = MessageTypeRegistry.parse_message(data)
        assert isinstance(msg, ToolResultMessage)
        assert len(msg.tool_results) == 1

    def test_parse_message_ai_chunk(self):
        """测试解析 AI 块消息"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "type": "ai_chunk",
            "content": "Hello",
            "chunk_index": 0
        }
        msg = MessageTypeRegistry.parse_message(data)
        assert isinstance(msg, AIChunkMessage)
        assert msg.content == "Hello"

    def test_parse_message_tool_call(self):
        """测试解析工具调用消息"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "type": "tool_call",
            "tool_calls": [
                {"id": "call-1", "name": "test", "arguments": '{}'}
            ]
        }
        msg = MessageTypeRegistry.parse_message(data)
        assert isinstance(msg, ToolCallMessage)
        assert len(msg.tool_calls) == 1

    def test_parse_message_finish(self):
        """测试解析完成消息"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "type": "finish",
            "reason": "complete"
        }
        msg = MessageTypeRegistry.parse_message(data)
        assert isinstance(msg, FinishMessage)
        assert msg.reason == "complete"

    def test_parse_message_error(self):
        """测试解析错误消息"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "type": "error",
            "error_code": "test_error",
            "error_message": "Test error message"
        }
        msg = MessageTypeRegistry.parse_message(data)
        assert isinstance(msg, ErrorMessage)
        assert msg.error_code == "test_error"

    def test_parse_message_agent_task(self):
        """测试解析 Agent 任务消息"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "type": "agent_task",
            "trigger_type": "user_input"
        }
        msg = MessageTypeRegistry.parse_message(data)
        assert isinstance(msg, AgentTaskMessage)
        assert msg.trigger_type == TriggerType.USER_INPUT

    def test_parse_message_tool_execution(self):
        """测试解析工具执行消息"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "type": "tool_execution",
            "tool_calls": [
                {"id": "call-1", "name": "test", "arguments": '{}'}
            ]
        }
        msg = MessageTypeRegistry.parse_message(data)
        assert isinstance(msg, ToolExecutionMessage)
        assert len(msg.tool_calls) == 1

    def test_parse_message_missing_type(self):
        """测试解析消息 - 缺少 type 字段"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456"
        }
        with pytest.raises(ValueError, match="Missing 'type' field"):
            MessageTypeRegistry.parse_message(data)

    def test_parse_message_unknown_type(self):
        """测试解析消息 - 未知类型"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "type": "unknown_type"
        }
        with pytest.raises(ValueError, match="Unknown message type"):
            MessageTypeRegistry.parse_message(data)

    def test_preprocess_data_timestamp_string(self):
        """测试预处理数据 - 时间戳字符串"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "type": "user_input",
            "content": "Hello",
            "timestamp": "1234567890.123"
        }
        msg = MessageTypeRegistry.parse_message(data)
        assert msg.timestamp == 1234567890.123

    def test_preprocess_data_integer_field_from_string(self):
        """测试预处理数据 - 整数字段从字符串转换"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "type": "ai_chunk",
            "content": "Hello",
            "chunk_index": "5"
        }
        msg = MessageTypeRegistry.parse_message(data)
        assert msg.chunk_index == 5

    def test_preprocess_data_boolean_field_from_string(self):
        """测试预处理数据 - 布尔字段从字符串转换"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "type": "tool_result",
            "tool_results": [
                {"tool_call_id": "call-1", "success": "true", "result": "Success"}
            ]
        }
        msg = MessageTypeRegistry.parse_message(data)
        assert msg.tool_results[0].success is True

    def test_preprocess_data_boolean_false_from_string(self):
        """测试预处理数据 - 布尔 false 从字符串转换"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "type": "tool_result",
            "tool_results": [
                {"tool_call_id": "call-1", "success": "false", "result": "Failed"}
            ]
        }
        msg = MessageTypeRegistry.parse_message(data)
        assert msg.tool_results[0].success is False

    def test_preprocess_data_list_field_from_string(self):
        """测试预处理数据 - 列表字段从字符串转换"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "type": "tool_call",
            "tool_calls": '[{"id": "call-1", "name": "test", "arguments": "{}"}]'
        }
        msg = MessageTypeRegistry.parse_message(data)
        assert len(msg.tool_calls) == 1
        assert msg.tool_calls[0].name == "test"

    def test_preprocess_data_dict_field_from_string(self):
        """测试预处理数据 - 字典字段从字符串转换"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "type": "user_input",
            "content": "Hello",
            "meta": '{"key": "value"}'
        }
        msg = MessageTypeRegistry.parse_message(data)
        assert msg.meta == {"key": "value"}

    def test_preprocess_data_dict_field_empty_string(self):
        """测试预处理数据 - 字典字段空字符串"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "type": "user_input",
            "content": "Hello",
            "meta": ""
        }
        msg = MessageTypeRegistry.parse_message(data)
        assert msg.meta == {}

    def test_preprocess_data_dict_field_null_string(self):
        """测试预处理数据 - 字典字段 'null' 字符串"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "type": "user_input",
            "content": "Hello",
            "meta": "null"
        }
        msg = MessageTypeRegistry.parse_message(data)
        assert msg.meta == {}

    def test_preprocess_data_dict_field_none(self):
        """测试预处理数据 - 字典字段 None"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "type": "user_input",
            "content": "Hello",
            "meta": None
        }
        msg = MessageTypeRegistry.parse_message(data)
        assert msg.meta == {}

    def test_is_type_of_direct_match(self):
        """测试 _is_type_of 方法 - 直接匹配"""
        assert MessageTypeRegistry._is_type_of(str, str) is True
        assert MessageTypeRegistry._is_type_of(int, int) is True
        assert MessageTypeRegistry._is_type_of(str, int) is False

    def test_is_type_of_optional_match(self):
        """测试 _is_type_of 方法 - Optional 类型匹配"""
        from typing import Optional
        assert MessageTypeRegistry._is_type_of(Optional[str], str) is True
        assert MessageTypeRegistry._is_type_of(Optional[int], int) is True
        assert MessageTypeRegistry._is_type_of(Optional[str], int) is False


class TestRegisterMessageDecorator:
    """测试 register_message 装饰器"""

    def test_register_message_decorator(self):
        """测试使用装饰器注册消息"""
        # 创建一个测试消息类
        @register_message
        class DecoratedTestMessage(BaseMessage):
            type: Literal["decorated_test"] = "decorated_test"

            @classmethod
            def get_message_type(cls):
                return "decorated_test"

        # 验证已注册
        assert MessageTypeRegistry.get_class("decorated_test") == DecoratedTestMessage

        # 验证可以解析
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "type": "decorated_test"
        }
        msg = MessageTypeRegistry.parse_message(data)
        assert isinstance(msg, DecoratedTestMessage)


class TestMessageSerialization:
    """测试消息序列化和反序列化"""

    def test_user_input_message_round_trip(self):
        """测试用户输入消息序列化往返"""
        original = UserInputMessage(
            request_id="req-123",
            conversation_id="conv-456",
            content="Hello",
            user_message_id="msg-789",
            meta={"key": "value"}
        )
        data = original.model_dump()
        restored = UserInputMessage(**data)
        assert restored.request_id == original.request_id
        assert restored.content == original.content
        assert restored.meta == original.meta

    def test_tool_result_message_round_trip(self):
        """测试工具结果消息序列化往返"""
        original = ToolResultMessage(
            request_id="req-123",
            conversation_id="conv-456",
            tool_results=[
                ToolResultItem(tool_call_id="call-1", success=True, result="Success")
            ]
        )
        data = original.model_dump()
        restored = ToolResultMessage(**data)
        assert len(restored.tool_results) == 1
        assert restored.tool_results[0].tool_call_id == "call-1"

    def test_error_message_round_trip(self):
        """测试错误消息序列化往返"""
        original = ErrorMessage(
            request_id="req-123",
            conversation_id="conv-456",
            error_code="test_error",
            error_message="Test message"
        )
        data = original.model_dump()
        restored = ErrorMessage(**data)
        assert restored.error_code == "test_error"
        assert restored.error_message == "Test message"

    def test_message_json_serialization(self):
        """测试 JSON 序列化"""
        msg = UserInputMessage(
            request_id="req-123",
            conversation_id="conv-456",
            content="Hello"
        )
        json_str = msg.model_dump_json()
        assert "user_input" in json_str
        assert "req-123" in json_str
        assert "Hello" in json_str


class TestBoundaryConditions:
    """测试边界条件和异常情况"""

    def test_empty_content_in_user_input(self):
        """测试用户输入消息空内容"""
        msg = UserInputMessage(
            request_id="req-123",
            conversation_id="conv-456",
            content=""
        )
        assert msg.content == ""

    def test_very_long_content(self):
        """测试超长内容"""
        long_content = "A" * 10000
        msg = UserInputMessage(
            request_id="req-123",
            conversation_id="conv-456",
            content=long_content
        )
        assert len(msg.content) == 10000

    def test_special_characters_in_content(self):
        """测试内容中的特殊字符"""
        special_content = "Hello\n\t\r\f\bWorld!\"'\\"
        msg = UserInputMessage(
            request_id="req-123",
            conversation_id="conv-456",
            content=special_content
        )
        assert msg.content == special_content

    def test_unicode_in_content(self):
        """测试内容中的 Unicode 字符"""
        unicode_content = "Hello 世界! 🌍🚀"
        msg = UserInputMessage(
            request_id="req-123",
            conversation_id="conv-456",
            content=unicode_content
        )
        assert msg.content == unicode_content

    def test_empty_tool_results_list(self):
        """测试空工具结果列表"""
        msg = ToolResultMessage(
            request_id="req-123",
            conversation_id="conv-456",
            tool_results=[]
        )
        assert len(msg.tool_results) == 0

    def test_empty_tool_calls_list(self):
        """测试空工具调用列表"""
        msg = ToolCallMessage(
            request_id="req-123",
            conversation_id="conv-456",
            tool_calls=[]
        )
        assert len(msg.tool_calls) == 0

    def test_large_chunk_index(self):
        """测试大块索引"""
        msg = AIChunkMessage(
            request_id="req-123",
            conversation_id="conv-456",
            chunk_index=999999
        )
        assert msg.chunk_index == 999999

    def test_negative_chunk_index(self):
        """测试负块索引"""
        msg = AIChunkMessage(
            request_id="req-123",
            conversation_id="conv-456",
            chunk_index=-1
        )
        assert msg.chunk_index == -1

    def test_zero_timestamp(self):
        """测试零时间戳"""
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "type": "user_input",
            "content": "Hello",
            "timestamp": "0"
        }
        msg = MessageTypeRegistry.parse_message(data)
        assert msg.timestamp == 0.0

    def test_invalid_json_in_list_field(self):
        """测试列表字段中的无效 JSON"""
        # 这应该不会抛出异常，而是保留原始字符串
        data = {
            "request_id": "req-123",
            "conversation_id": "conv-456",
            "type": "tool_call",
            "tool_calls": "invalid json"
        }
        # 预期会抛出异常，因为 JSON 解析失败
        with pytest.raises((ValueError, json.JSONDecodeError)):
            MessageTypeRegistry.parse_message(data)

    def test_meta_with_nested_structure(self):
        """测试嵌套结构的 meta"""
        nested_meta = {
            "level1": {
                "level2": {
                    "level3": "value"
                }
            },
            "array": [1, 2, 3]
        }
        msg = UserInputMessage(
            request_id="req-123",
            conversation_id="conv-456",
            content="Hello",
            meta=nested_meta
        )
        assert msg.meta == nested_meta


class TestAllMessageTypesHaveCorrectType:
    """测试所有消息类型都有正确的 type 字段"""

    def test_all_message_types(self):
        """测试所有消息类型的 type 字段值正确"""
        messages = [
            (UserInputMessage, "user_input"),
            (ToolResultMessage, "tool_result"),
            (AIChunkMessage, "ai_chunk"),
            (ToolCallMessage, "tool_call"),
            (FinishMessage, "finish"),
            (ErrorMessage, "error"),
            (AgentTaskMessage, "agent_task"),
            (ToolExecutionMessage, "tool_execution"),
        ]

        for message_class, expected_type in messages:
            msg = message_class(
                request_id="req-123",
                conversation_id="conv-456",
                **self.get_message_specific_data(message_class)
            )
            assert msg.type == expected_type, f"{message_class.__name__} has incorrect type"

    def get_message_specific_data(self, message_class):
        """获取特定消息类型所需的数据"""
        if message_class == UserInputMessage:
            return {"content": "Hello"}
        elif message_class == ToolResultMessage:
            return {"tool_results": []}
        elif message_class == AIChunkMessage:
            return {}
        elif message_class == ToolCallMessage:
            return {"tool_calls": []}
        elif message_class == FinishMessage:
            return {}
        elif message_class == ErrorMessage:
            return {}
        elif message_class == AgentTaskMessage:
            return {"trigger_type": TriggerType.USER_INPUT}
        elif message_class == ToolExecutionMessage:
            return {"tool_calls": []}
        return {}
