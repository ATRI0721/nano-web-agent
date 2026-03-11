"""LLM 类型定义和接口"""

from abc import ABC, abstractmethod
from typing import Any, AsyncGenerator

from app.ai.schema import AgentResponse


class BaseLLM(ABC):
    """LLM 客户端抽象基类

    定义了所有 LLM 客户端实现必须遵循的接口。
    具体实现处理每个 LLM API 的特定细节，同时保持一致的接口。

    Usage:
        继承此类并实现 chat 方法以支持特定的 LLM 提供商。
    """

    @abstractmethod
    async def chat(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
        **kwargs: Any,
    ) -> AsyncGenerator[AgentResponse, None]:
        """发送聊天完成请求

        Args:
            messages: 消息字典列表，每个字典必须包含 'role' 和 'content' 字段
            tools: 可选的工具定义列表，使用 OpenAI 格式
            **kwargs: 特定于模型的附加参数（如 temperature、max_tokens 等）

        Yields:
            AgentResponse: 异步生成器，产出包含内容和/或工具调用的响应对象

        Raises:
            ValueError: 当 messages 参数无效时
            RuntimeError: 当 API 调用失败时

        Note:
            - 实现应该支持流式响应
            - 每次调用应该生成多个 AgentResponse 对象：
              - type='text' 的响应包含文本内容
              - type='tool_calls' 的响应包含工具调用列表
              - type='finish' 的响应表示完成
        """
        pass
