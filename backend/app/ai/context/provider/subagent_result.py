"""
Subagent Result Context Provider - 子代理结果上下文提供器

从 SubagentService 获取子代理的执行结果，并将结果作为 system 消息添加到上下文中。

当父对话需要获取子代理的执行结果时，此 provider 会：
1. 调用 SubagentService.get_subagent_result() 获取已完成的子代理结果
2. 将每个子代理结果转换为 role="system" 的 AgentMessage
3. 添加到上下文消息列表结尾
"""

from typing import Any

from app.ai.context.base import Context
from app.ai.context.provider.base import ContextProvider
from app.ai.schema import AgentRequest
from app.application.schema.message import AgentTaskMessage
from app.core.container import container
from app.core.logger import logger


class SubagentResultProvider(ContextProvider):
    """子代理结果上下文提供器"""

    @property
    def name(self) -> str:
        return "subagent_result"

    @property
    def description(self) -> str:
        return "获取子代理执行结果，将完成的子代理摘要作为 system 消息添加到上下文"

    @property
    def parameters(self) -> dict[str, Any]:
        return {}

    async def provide(self, context: Context, request: AgentTaskMessage) -> Context:
        """
        获取子代理结果并添加到上下文

        Args:
            context: 当前上下文
            request: Agent 任务消息

        Returns:
            包含子代理结果消息的新上下文
        """
        # 从容器获取 SubagentService
        try:
            subagent_service = container.subagent_service()
        except KeyError:
            logger.warning("SubagentService not found in container")
            return context

        conversation_id = request.request_id

        # 获取子代理结果（会自动将结果作为 system 消息存入对话）
        results = await subagent_service.get_subagent_result(conversation_id)

        if not results:
            # 没有子代理结果，返回原上下文
            return context

        # 构建子代理结果消息列表
        subagent_messages = []
        for result in results:
            subagent_id = result["subagent_conversation_id"]
            summary = result["summary"]
            status = result.get("status", "completed")

            # 构建友好的结果消息
            content = (
                f"[Subagent {subagent_id}] Status: {status}\n"
                f"Summary: {summary}"
            )

            subagent_messages.append(
                AgentRequest(
                    role="system",
                    content=content,
                )
            )

        new_messages = context.messages + subagent_messages

        return Context(messages=new_messages)
