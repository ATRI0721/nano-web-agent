"""内存上下文提供者 - 将用户记忆注入到 Agent 上下文中"""

from typing import Any

from app.ai.context.base import Context
from app.ai.context.provider.base import ContextProvider
from app.ai.repository.memory import memory_repository
from app.ai.schema import AgentMessage
from app.application.schema.message import AgentTaskMessage


class MemoryProvider(ContextProvider):
    """内存上下文提供者

    自动加载用户的长期和短期记忆，并将它们作为系统消息添加到上下文中

    记忆消息会插入到系统消息之后，其他消息之前，确保 Agent 能够看到用户的历史信息
    """

    def __init__(self):
        """初始化内存提供者"""
        self._repository = memory_repository

    @property
    def name(self) -> str:
        """提供者名称"""
        return "memory"

    @property
    def description(self) -> str:
        """提供者描述"""
        return "获取用户的长期和短期记忆，自动注入到 Agent 上下文中"

    @property
    def parameters(self) -> dict[str, Any]:
        """参数架构"""
        return {
            "type": "object",
            "properties": {
                "memory_type": {
                    "type": "string",
                    "description": "记忆类型：'all'(全部), 'long_term'(仅长期), 'short_term'(仅短期)",
                    "enum": ["all", "long_term", "short_term"],
                    "default": "all"
                }
            },
            "required": []
        }

    async def provide(self, context: Context, request: AgentTaskMessage) -> Context:
        """提供用户内存到 Agent 上下文

        Args:
            context: 当前上下文
            request: Agent 任务消息

        Returns:
            包含内存消息的更新上下文
        """
        # 从 meta 中获取用户邮箱
        user_email = request.meta.get("user_email")
        if not user_email:
            return context

        # 从提供者配置中获取记忆类型，默认为 "all"
        memory_type = request.meta.get("memory_type", "all")

        memory_parts = []

        # 添加长期记忆
        if memory_type in ("all", "long_term"):
            long_term_memory = await self._repository.get_memory(user_email, "long_term")
            if long_term_memory.strip():
                memory_parts.append(f"## 长期记忆\n{long_term_memory}")

        # 添加短期记忆
        if memory_type in ("all", "short_term"):
            short_term_memory = await self._repository.get_memory(user_email, "short_term")
            if short_term_memory.strip():
                memory_parts.append(f"## 短期记忆\n{short_term_memory}")

        # 如果没有记忆内容，返回原上下文
        if not memory_parts:
            return context

        # 合并所有记忆部分为单条系统消息
        memory_content = "# 用户记忆\n" + "\n\n".join(memory_parts)
        memory_message = AgentMessage(role="system", content=memory_content)

        # 修正插入位置：内存消息应该插入到系统消息之后
        # 而不是作为第一条消息
        return self._insert_memory_message(context, memory_message)

    def _insert_memory_message(self, context: Context, memory_message: AgentMessage) -> Context:
        """将内存消息插入到适当位置

        内存消息应该插入到所有系统消息之后，第一条非系统消息之前

        Args:
            context: 当前上下文
            memory_message: 要插入的内存消息

        Returns:
            包含内存消息的新上下文
        """
        messages = context.messages.copy()
        # 找到第一个非系统消息的位置
        insert_idx = 0
        for i, msg in enumerate(messages):
            if msg.role != "system":
                insert_idx = i
                break
            insert_idx = i + 1

        messages.insert(insert_idx, memory_message)
        return Context(messages)
