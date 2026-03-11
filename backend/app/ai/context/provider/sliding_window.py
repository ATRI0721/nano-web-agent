from typing import Any

from app.ai.context.base import Context
from app.ai.context.provider.base import ContextProvider
from app.application.schema.message import AgentTaskMessage


class SlidingWindow(ContextProvider):
    """滑动窗口上下文提供者

    保留最近的 N 条历史消息
    """

    @property
    def name(self) -> str:
        """提供者名称"""
        return "sliding_window"

    @property
    def description(self) -> str:
        """提供者描述"""
        return "历史消息滑动窗口, 保留最近的N条消息"

    @property
    def parameters(self) -> dict[str, Any]:
        """参数架构"""
        return {
            "type": "object",
            "properties": {
                "window_size": {
                    "type": "integer",
                    "description": "历史消息窗口大小",
                    "default": 10,
                    "minimum": 1,
                    "maximum": 1000,
                }
            },
            "required": []
        }

    async def provide(self, context: Context, request: AgentTaskMessage) -> Context:
        """提供滑动窗口上下文

        Args:
            context: 当前上下文
            request: Agent 任务消息

        Returns:
            可能被截断的上下文
        """
        window_size = request.meta.get("window_size", 10)

        # 验证 window_size 是有效的正整数
        if not isinstance(window_size, int) or window_size <= 0:
            from app.core.logger import logger
            logger.warning(f"Invalid window_size: {window_size}, using default 10")
            window_size = 10

        if len(context.messages) <= window_size:
            return context

        # 保留最近 window_size 条消息
        return Context(context.messages[-window_size:])