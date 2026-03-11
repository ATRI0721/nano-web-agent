from dataclasses import dataclass, field
import json
import logging
from typing import Any, Literal

from app.database.schema import Message

logger = logging.getLogger(__name__)

@dataclass
class AgentMessage:
    """代理消息基类

    表示代理系统中的基础消息类型，包含角色和内容。
    """
    role: Literal["system", "assistant", "user", "tool"]
    content: str = ""

    def to_dict(self) -> dict[str, Any]:
        """将消息转换为字典格式

        Returns:
            dict[str, Any]: 包含 role 和 content 的字典
        """
        return {
            "role": self.role,
            "content": self.content or ""
        }

@dataclass
class ToolCall:
    """表示代理的工具调用

    包含工具调用的 ID、名称和参数。

    Attributes:
        id: 工具调用的唯一标识符
        name: 工具名称
        arguments: 工具参数字典
    """
    id: str
    name: str
    arguments: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        """将工具调用转换为字典格式

        Returns:
            dict[str, Any]: 符合 OpenAI 工具调用格式的字典
        """
        return {
            "id": self.id,
            "type": "function",
            "function": {
                "name": self.name,
                "arguments": json.dumps(self.arguments)
            }
        }

@dataclass
class AgentResponse(AgentMessage):
    """代理响应消息

    表示代理的响应，可以是文本、工具调用或完成信号。

    Attributes:
        role: 消息角色，固定为 "assistant"
        type: 响应类型，可以是 "text"、"tool_calls" 或 "finish"
        tool_calls: 工具调用列表
    """
    role: Literal["assistant"] = "assistant"
    type: Literal["text", "tool_calls", "finish"] = "text"
    tool_calls: list[ToolCall] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """将响应转换为字典格式

        Returns:
            dict[str, Any]: 包含响应数据的字典，仅在存在工具调用时包含 tool_calls 字段
        """
        result = super().to_dict()
        # 仅在存在实际工具调用时包含 tool_calls 字段
        if self.tool_calls:
            result["tool_calls"] = [
                tc.to_dict() for tc in self.tool_calls
            ]
        return result

@dataclass
class AgentRequest(AgentMessage):
    """代理请求消息

    表示向代理发送的请求，可以是用户或系统消息。

    Attributes:
        role: 消息角色，可以是 "user" 或 "system"
    """
    role: Literal["user", "system"] = "user"

    def to_dict(self) -> dict[str, Any]:
        """将请求转换为字典格式

        Returns:
            dict[str, Any]: 包含 role 和 content 的字典
        """
        return {
            "role": self.role,
            "content": self.content or "",
        }

@dataclass
class ToolResult(AgentMessage):
    """工具执行结果

    表示工具调用的执行结果，用于返回给代理。

    Attributes:
        role: 消息角色，固定为 "tool"
        tool_call_id: 关联的工具调用 ID
    """
    role: Literal["tool"] = "tool"
    tool_call_id: str = ""

    def to_dict(self) -> dict[str, Any]:
        """将工具结果转换为字典格式

        Returns:
            dict[str, Any]: 包含 role、content 和 tool_call_id 的字典
        """
        return {
            "role": "tool",
            "content": self.content or "",
            "tool_call_id": self.tool_call_id,
        }


def deserialize_message(data: dict[str, Any]) -> AgentMessage:
    """统一的消息反序列化函数，根据 role 字段选择正确的类型

    Args:
        data: 序列化的消息字典

    Returns:
        AgentMessage: 反序列化后的消息对象（AgentMessage 子类）

    Raises:
        ValueError: data 格式错误或缺少必需字段

    Note:
        对于工具调用的反序列化，如果遇到错误会记录日志并跳过该工具调用，
        而不是中断整个消息的反序列化过程。
    """
    # 验证输入格式
    if not isinstance(data, dict):
        raise ValueError("Message data must be a dictionary")

    role = data.get("role")
    if not role:
        raise ValueError("Message role is required")

    if role == "tool":
        return ToolResult(
            role="tool",
            content=data.get("content", ""),
            tool_call_id=data.get("tool_call_id", ""),
        )
    elif role == "assistant":
        # 安全地处理工具调用反序列化
        tool_calls = []
        for tc in data.get("tool_calls", []):
            try:
                # 提取工具调用参数，并进行安全的 JSON 解析
                args = {}
                if tc.get("function", {}).get("arguments"):
                    try:
                        args = json.loads(tc["function"]["arguments"])
                    except json.JSONDecodeError as e:
                        logger.error(f"Failed to parse tool call arguments: {e}")
                        continue

                tool_calls.append(ToolCall(
                    id=tc["id"],
                    name=tc["function"]["name"],
                    arguments=args,
                ))
            except (KeyError, AttributeError) as e:
                logger.error(f"Failed to deserialize tool call: {e}")
                continue

        return AgentResponse(
            role="assistant",
            content=data.get("content", ""),
            tool_calls=tool_calls,
        )
    elif role in ("user", "system"):
        return AgentRequest(
            role=role,
            content=data.get("content", ""),
        )
    else:
        # 未知角色的后备处理
        return AgentMessage(
            role=role or "user",
            content=data.get("content", ""),
        )


def deserialize_messages(data: list[dict]) -> list[AgentMessage]:
    """批量反序列化消息列表

    Args:
        data: 序列化的消息字典列表

    Returns:
        list[AgentMessage]: 反序列化后的消息列表

    Note:
        如果单个消息反序列化失败，会记录错误并跳过该消息，
        继续处理列表中的其他消息。
    """
    messages = []
    for i, d in enumerate(data):
        try:
            messages.append(deserialize_message(d))
        except Exception as e:
            logger.error(f"Failed to deserialize message at index {i}: {e}")
            continue
    return messages


def db_to_agent_schema(messages: list[Message]) -> list[AgentMessage]:
    """将数据库消息对象转换为代理消息对象

    Args:
        messages: 数据库消息对象列表

    Returns:
        list[AgentMessage]: 代理消息对象列表

    Raises:
        ValueError: 消息角色无效时抛出异常
        AttributeError: 消息对象缺少必需属性时抛出异常

    Note:
        处理 assistant 角色的消息时，会将其关联的工具调用结果也添加到列表中。
        如果遇到错误会记录日志并跳过该消息，继续处理其他消息。
    """
    agent_messages = []
    for msg in messages:
        try:
            # 处理助手消息
            if msg.role == "assistant":
                agent_messages.append(AgentResponse(
                    role="assistant",
                    content=msg.content or "",
                    tool_calls=[
                        ToolCall(
                            id=tc.tool_call_id,
                            name=tc.name,
                            arguments=tc.arguments,
                        )
                        for tc in msg.tool_calls
                    ],
                ))
                # 添加工具调用结果
                for tc in msg.tool_calls:
                    if tc.tool_result:
                        agent_messages.append(ToolResult(
                            role="tool",
                            content=tc.tool_result.content or "",
                            tool_call_id=tc.tool_call_id,
                        ))
            # 处理用户或系统消息
            elif msg.role == "user" or msg.role == "system":
                agent_messages.append(AgentRequest(
                    role=msg.role,
                    content=msg.content or "",
                ))
            else:
                raise ValueError(f"Invalid message role: {msg.role}")

        except (ValueError, AttributeError) as e:
            logger.error(f"Failed to convert message to agent schema: {e}")
            continue
        except Exception as e:
            logger.error(f"Unexpected error converting message: {e}")
            continue

    return agent_messages
