"""Memory tools for managing user long-term and short-term memory."""

from typing import Any, Literal

from app.ai.tools.base import Tool
from app.ai.repository.memory import memory_repository
from app.application.schema.message import ToolExecutionMessage

type MemoryType = Literal["long_term", "short_term"]


class MemoryTool(Tool):
    """
    Memory management tool for reading and writing user memory.

    Supports both long-term and short-term memory operations:
    - read: Retrieve memory content
    - append: Add new content to existing memory
    - update: Replace entire memory content
    """

    @property
    def name(self) -> str:
        return "memory"

    @property
    def description(self) -> str:
        return "管理用户的长期和短期记忆，支持读取、追加和更新操作。长期记忆用于存储持久信息（如偏好、重要事实），短期记忆用于临时会话信息"

    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "operation": {
                    "type": "string",
                    "description": "操作类型：read(读取)、append(追加)、update(更新)",
                    "enum": ["read", "append", "update"]
                },
                "memory_type": {
                    "type": "string",
                    "description": "记忆类型：long_term(长期记忆)、short_term(短期记忆)",
                    "enum": ["long_term", "short_term"]
                },
                "content": {
                    "type": "string",
                    "description": "要写入的内容（append 和 update 操作需要）"
                }
            },
            "required": ["operation", "memory_type"]
        }

    async def execute(
        self,
        execution_message: ToolExecutionMessage,
        operation: str,
        memory_type: Literal["long_term", "short_term"],
        content: str | None = None,
        **kwargs: Any
    ) -> str:
        """
        Execute memory operation.

        Args:
            execution_message: The tool execution message containing context
            operation: Operation type (read, append, update)
            memory_type: Memory type (long_term or short_term)
            content: Content to write (for append and update operations)

        Returns:
            Operation result message
        """
        # Get user email from meta
        user_email = execution_message.meta.get("user_email")
        if not user_email:
            return "错误：无法获取用户邮箱，请确保 meta 中包含 user_email"

        # Validate operation
        if operation not in ("read", "append", "update"):
            return f"错误：不支持的操作类型 '{operation}'，请使用 read、append 或 update"

        # Validate memory_type
        if memory_type not in ("long_term", "short_term"):
            return f"错误：不支持的记忆类型 '{memory_type}'，请使用 long_term 或 short_term"

        try:
            if operation == "read":
                return await self._read_memory(user_email, memory_type)
            elif operation == "append":
                if not content or not content.strip():
                    return "错误：append 操作需要提供 content 参数"
                return await self._append_memory(user_email, memory_type, content)
            elif operation == "update":
                if not content or not content.strip():
                    return "错误：update 操作需要提供 content 参数"
                return await self._update_memory(user_email, memory_type, content)
        except Exception as e:
            return f"错误：操作失败 - {e}"

    async def _read_memory(self, user_email: str, memory_type: MemoryType) -> str:
        """Read user memory."""
        content = await memory_repository.get_memory(user_email, memory_type)
        memory_label = "长期记忆" if memory_type == "long_term" else "短期记忆"

        if not content.strip():
            return f"[{memory_label}]\n（暂无内容）"
        return f"[{memory_label}]\n{content}"

    async def _append_memory(self, user_email: str, memory_type: MemoryType, content: str) -> str:
        """Append content to user memory."""
        await memory_repository.append_memory(user_email, content, memory_type)
        memory_label = "长期记忆" if memory_type == "long_term" else "短期记忆"
        return f"成功：已追加内容到{memory_label}"

    async def _update_memory(self, user_email: str, memory_type: MemoryType, content: str) -> str:
        """Update user memory with new content."""
        await memory_repository.update_memory(user_email, content, memory_type)
        memory_label = "长期记忆" if memory_type == "long_term" else "短期记忆"
        return f"成功：已更新{memory_label}"
