from typing import Any

from app.ai.context.base import Context
from app.ai.context.provider.base import ContextProvider
from app.ai.repository.history import RedisHistoryRepository
from app.application.schema.message import AgentTaskMessage


class HistoryProvider(ContextProvider):
    """历史上下文提供者

    获取历史对话内容，包括最新的用户消息
    """

    def __init__(self):
        """初始化历史提供者"""
        self._repository = RedisHistoryRepository()

    @property
    def name(self) -> str:
        """提供者名称"""
        return "history"

    @property
    def description(self) -> str:
        """提供者描述"""
        return "获取历史对话内容, 包括最新的用户消息"

    @property
    def parameters(self) -> dict[str, Any]:
        """参数架构"""
        return {}

    async def provide(self, context: Context, request: AgentTaskMessage) -> Context:
        """提供历史消息上下文

        Args:
            context: 当前上下文
            request: agent 任务请求

        Returns:
            包含历史消息的上下文
        """
        # 检查 request_id 存在性
        conversation_id = getattr(request, 'request_id', None) or request.meta.get('conversation_id')
        if not conversation_id:
            from app.core.logger import logger
            logger.warning("No conversation_id found in request")
            return context

        history = await self._repository.get_history(conversation_id)
        messages = context.messages + history
        return Context(messages)
