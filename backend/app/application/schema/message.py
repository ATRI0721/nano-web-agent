"""
消息类型定义和注册表
定义所有消息类型和序列化反序列化逻辑
"""

import time
import json
from typing import Literal, Optional, Union, Type, Dict, Any, get_origin, get_args
from enum import Enum
from app.core.logger import logger
from pydantic import BaseModel, Field, field_validator

class MessageType(str, Enum):
    """消息类型枚举"""
    USER_INPUT = "user_input"
    TOOL_RESULT = "tool_result"
    AI_CHUNK = "ai_chunk"
    TOOL_CALL = "tool_call"
    FINISH = "finish"
    ERROR = "error"
    AGENT_TASK = "agent_task"
    TOOL_EXECUTION = "tool_execution"


class BaseMessage(BaseModel):
    """基础消息模型"""
    request_id: str = Field(description="请求唯一ID")
    conversation_id: str = Field(description="对话ID")
    type: str = Field(description="消息类型")
    timestamp: float = Field(default_factory=time.time, description="时间戳")
    meta: dict[str, Any] = Field(default_factory=dict, description="元数据")

    @field_validator('meta', mode='before')
    @classmethod
    def validate_meta(cls, v):
        """验证并转换 meta 字段"""
        if isinstance(v, str):
            if v.strip() == "" or v.lower() == "null":
                return {}
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                return {}
        if v is None:
            return {}
        return v

    @classmethod
    def get_message_type(cls) -> str:
        """获取消息类型"""
        raise NotImplementedError


class UserInputMessage(BaseMessage):
    """用户输入消息"""
    type: Literal["user_input"] = "user_input"
    content: str = Field(description="用户输入内容")
    user_message_id: str = Field(default="", description="用户消息ID")

    @classmethod
    def get_message_type(cls) -> str:
        return MessageType.USER_INPUT.value


class ToolResultMessage(BaseMessage):
    """工具调用结果消息"""
    type: Literal["tool_result"] = "tool_result"
    tool_results: list["ToolResultItem"] = Field(description="工具调用结果列表")

    @classmethod
    def get_message_type(cls) -> str:
        return MessageType.TOOL_RESULT.value

    @field_validator('tool_results', mode='before')
    @classmethod
    def validate_tool_results(cls, v):
        """验证并转换 tool_results 字段"""
        if isinstance(v, str):
            return json.loads(v)
        return v


class AIChunkMessage(BaseMessage):
    """AI流式输出块消息"""
    type: Literal["ai_chunk"] = "ai_chunk"
    content: Optional[str] = Field(default=None, description="消息内容")
    chunk_index: int = Field(default=0, description="块索引")

    @classmethod
    def get_message_type(cls) -> str:
        return MessageType.AI_CHUNK.value


class ToolCallItem(BaseModel):
    """单个工具调用项"""
    id: str = Field(description="工具调用ID")
    name: str = Field(description="工具名称")
    arguments: str = Field(description="工具参数JSON字符串")


class ToolCallMessage(BaseMessage):
    """工具调用请求消息"""
    type: Literal["tool_call"] = "tool_call"
    tool_calls: list[ToolCallItem] = Field(description="工具调用列表")

    @classmethod
    def get_message_type(cls) -> str:
        return MessageType.TOOL_CALL.value

    @field_validator('tool_calls', mode='before')
    @classmethod
    def validate_tool_calls(cls, v):
        """验证并转换 tool_calls 字段"""
        if isinstance(v, str):
            return json.loads(v)
        return v


class FinishMessage(BaseMessage):
    """处理完成消息"""
    type: Literal["finish"] = "finish"
    reason: str = Field(default="complete", description="结束原因")

    @classmethod
    def get_message_type(cls) -> str:
        return MessageType.FINISH.value


class ErrorMessage(BaseMessage):
    """错误消息"""
    type: Literal["error"] = "error"
    error_code: str = Field(default="unknown", description="错误代码")
    error_message: str = Field(default="", description="错误信息")

    @field_validator('error_code', mode='before')
    @classmethod
    def validate_error_code(cls, v):
        """验证并转换 error_code 字段"""
        if v is None or v == "null":
            return "unknown"
        if isinstance(v, str):
            if v.lower() in ("none", ""):
                return "unknown"
            return v
        return str(v)

    @field_validator('error_message', mode='before')
    @classmethod
    def validate_error_message(cls, v):
        """验证并转换 error_message 字段"""
        if v is None or v == "null":
            return ""
        if isinstance(v, str):
            if v.lower() == "none":
                return ""
            return v
        return str(v) if v is not None else ""

    @classmethod
    def get_message_type(cls) -> str:
        return MessageType.ERROR.value


class TriggerType(str, Enum):
    """触发类型枚举"""
    USER_INPUT = "user_input"
    TOOL_RESULT = "tool_result"
    SCHEDULED_TASK = "scheduled_task"


class AgentTaskMessage(BaseMessage):
    """Agent任务触发消息"""
    type: Literal["agent_task"] = "agent_task"
    trigger_type: TriggerType = Field(description="触发类型")

    @classmethod
    def get_message_type(cls) -> str:
        return MessageType.AGENT_TASK.value


class ToolResultItem(BaseModel):
    """单个工具调用结果项"""
    tool_call_id: str = Field(description="工具调用ID")
    success: bool = Field(default=True, description="执行是否成功")
    result: str = Field(description="执行结果或错误信息")

    @field_validator('result', mode='before')
    @classmethod
    def validate_result(cls, v):
        """验证并转换 result 字段"""
        if v is None or v == "null":
            return ""
        if isinstance(v, str):
            return v
        return str(v)


class ToolExecutionMessage(BaseMessage):
    """工具执行任务消息"""
    type: Literal["tool_execution"] = "tool_execution"
    tool_calls: list[ToolCallItem] = Field(description="工具调用列表")

    @classmethod
    def get_message_type(cls) -> str:
        return MessageType.TOOL_EXECUTION.value

    @field_validator('tool_calls', mode='before')
    @classmethod
    def validate_tool_calls(cls, v):
        """验证并转换 tool_calls 字段"""
        if isinstance(v, str):
            return json.loads(v)
        return v


class MessageTypeRegistry:
    """消息类型注册表，根据type字段自动映射到对应模型"""

    _registry: Dict[str, Type[BaseMessage]] = {}

    @classmethod
    def register(cls, message_class: Type[BaseMessage]):
        """注册消息类型"""
        msg_type = message_class.get_message_type()
        cls._registry[msg_type] = message_class
        return message_class

    @classmethod
    def get_class(cls, msg_type: str) -> Optional[Type[BaseMessage]]:
        """根据类型获取消息类"""
        return cls._registry.get(msg_type)

    @classmethod
    def parse_message(cls, data: Dict[str, Any]) -> BaseMessage:
        """根据type字段自动解析为对应消息对象"""

        msg_type = data.get("type")
        if not msg_type:
            raise ValueError("Missing 'type' field in message data")

        message_class = cls._registry.get(msg_type)
        if not message_class:
            raise ValueError(f"Unknown message type: {msg_type}")

        # 数据预处理
        try:
            processed_data = cls._preprocess_data(data, message_class)
        except Exception as e:
            logger.error(f"Error preprocessing message data: {e}, data: {data}")
            raise ValueError(f"Error preprocessing message: {e}")

        # 创建消息对象
        try:
            return message_class(**processed_data)
        except Exception as e:
            logger.error(
                f"Error creating message object: {e}, "
                f"message_class: {message_class.__name__}, "
                f"processed_data: {processed_data}, "
                f"original_data: {data}"
            )
            raise ValueError(f"Error creating {message_class.__name__}: {e}")

    @classmethod
    def _preprocess_data(cls, data: Dict[str, Any], message_class: Type[BaseMessage]) -> Dict[str, Any]:
        """预处理数据，处理Redis存储的类型转换"""
        processed = {}

        for field_name, field_info in message_class.model_fields.items():
            if field_name not in data:
                continue

            value = data[field_name]

            # 处理时间戳
            if field_name == "timestamp" and isinstance(value, str):
                processed[field_name] = float(value)

            # 处理整数字段
            elif cls._is_type_of(field_info.annotation, int):
                if isinstance(value, str) and value.isdigit():
                    processed[field_name] = int(value)
                else:
                    processed[field_name] = value

            # 处理布尔字段
            elif cls._is_type_of(field_info.annotation, bool):
                if isinstance(value, str):
                    processed[field_name] = value.lower() in ("true", "1", "yes")
                else:
                    processed[field_name] = value

            # 处理列表字段
            elif str(field_info.annotation).startswith("list") or str(field_info.annotation).startswith("List"):
                if isinstance(value, str):
                    try:
                        processed[field_name] = json.loads(value)
                    except json.JSONDecodeError:
                        processed[field_name] = value
                else:
                    processed[field_name] = value

            # 处理字典字段
            elif str(field_info.annotation).startswith("dict") or str(field_info.annotation).startswith("Dict"):
                if isinstance(value, str):
                    if value.strip() == "" or value.lower() == "null":
                        processed[field_name] = {}
                    else:
                        try:
                            processed[field_name] = json.loads(value)
                        except json.JSONDecodeError:
                            processed[field_name] = {}
                elif value is None:
                    processed[field_name] = {}
                else:
                    processed[field_name] = value

            # 处理字符串字段
            elif cls._is_type_of(field_info.annotation, str):
                if isinstance(value, str) and value.lower() == "null":
                    processed[field_name] = value
                else:
                    processed[field_name] = value

            else:
                processed[field_name] = value

        return processed

    @classmethod
    def _is_type_of(cls, annotation: Any, target_type: Type) -> bool:
        """检查注解是否为指定类型（包括Optional）"""
        # 直接匹配
        if annotation == target_type:
            return True

        # 处理 Optional[T] 或 Union[T, None]
        origin = get_origin(annotation)
        if origin is Union:
            args = get_args(annotation)
            return target_type in args

        return False


def register_message(cls):
    """装饰器：自动注册消息类型"""
    MessageTypeRegistry.register(cls)
    return cls


# 自动注册所有消息类型
MessageTypeRegistry.register(UserInputMessage)
MessageTypeRegistry.register(ToolResultMessage)
MessageTypeRegistry.register(AIChunkMessage)
MessageTypeRegistry.register(ToolCallMessage)
MessageTypeRegistry.register(FinishMessage)
MessageTypeRegistry.register(ErrorMessage)
MessageTypeRegistry.register(AgentTaskMessage)
MessageTypeRegistry.register(ToolExecutionMessage)
