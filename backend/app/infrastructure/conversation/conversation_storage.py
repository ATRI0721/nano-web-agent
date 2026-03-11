"""
会话存储服务

作为缓存和持久化的统一门面，整合 ConversationCache 和 self.persistence_storage 的功能。
"""

import json

from app.ai.schema import (
    AgentRequest,
    AgentResponse,
    ToolCall,
)
from app.application.interfaces.conversation_storage import IConversationStorage
from app.application.schema.message import (
    ToolResultMessage,
    ToolCallMessage,
    ToolResultItem,
    ToolCallItem,
)
from app.core.logger import logger
from app.core.utils import generate_uuid
from app.database import schema as db_schema
from app.infrastructure.conversation.conversation import conversation_cache
from app.infrastructure.conversation.persistence import AsyncPersistenceStorage


class ConversationStorage(IConversationStorage):
    """
    会话存储服务

    统一处理消息的缓存和持久化
    """
    def __init__(self):
        self._running = False
        self.persistence_storage = AsyncPersistenceStorage()

    async def start(self):
        """
        启动会话存储服务
        """
        await self.persistence_storage.start()

    async def stop(self):
        """
        停止会话存储服务
        """
        await self.persistence_storage.stop()

    # ==================== 会话查询 ====================

    async def get_conversation(self, conversation_id: str):
        """获取会话历史"""
        return await conversation_cache.get_conversation(conversation_id)

    # ==================== 消息处理 ====================

    async def save_message(
        self,
        conversation_id: str,
        message_id: str,
        role: str,
        content: str,
        message_type: str | None = None,
        status: str = "success",
    ) -> None:
        """
        统一处理消息存储（用户输入和AI消息）

        Args:
            conversation_id: 会话ID
            message_id: 消息ID
            role: 消息角色 ("user" 或 "assistant")
            content: 消息内容
            message_type: 消息类型 (assistant消息专用，如 "finish" 或 "tool_calls")
            status: 消息状态 (默认为 "success")
        """
        # 更新缓存
        if role == "user" or role == "system":
            await conversation_cache.append_message(
                conversation_id,
                AgentRequest(role=role, content=content)
            )
        elif role == "assistant":
            await conversation_cache.append_message(
                conversation_id,
                AgentResponse(
                    role=role,
                    content=content,
                    type=message_type or "finish", # type: ignore
                )
            )
        else:
            logger.warning(
                f"[{conversation_id}] Unknown message role: {role}, "
                f"message_id={message_id}"
            )

        # 持久化消息
        await self.persistence_storage.save_message(
            db_schema.Message(
                id=message_id,
                role=role,
                content=content,
                conversation_id=conversation_id,
                status=status,
            )
        )

        logger.info(
            f"[{conversation_id}] Saved message: role={role}, message_id={message_id}"
        )

    async def handle_tool_call(
        self,
        message: ToolCallMessage,
        content: str,
    ) -> None:
        """
        处理工具调用消息

        Args:
            message: 工具调用消息
            content: AI 响应内容
        """
        conversation_id = message.request_id
        ai_message_id = message.meta["ai_message_id"]
        tool_calls = message.tool_calls

        # 更新缓存
        await conversation_cache.append_message(
            conversation_id,
            AgentResponse(
                role="assistant",
                content=content,
                type="tool_calls",
                tool_calls=[
                    ToolCall(
                        id=tc.id,
                        name=tc.name,
                        arguments=tc.arguments if isinstance(tc.arguments, dict) else {},
                    ) for tc in tool_calls
                ],
            )
        )

        # 持久化消息
        await self.persistence_storage.save_message(
            db_schema.Message(
                id=ai_message_id,
                role="assistant",
                content=content,
                conversation_id=conversation_id,
                tool_calls=[
                    db_schema.ToolCall(
                        message_id=ai_message_id,
                        tool_call_id=tc.id,
                        name=tc.name,
                        arguments=json.dumps(tc.arguments),
                    ) for tc in tool_calls
                ]
            )
        )

        logger.info(
            f"[{conversation_id}] Handled tool call: ai_message_id={ai_message_id}, "
            f"count={len(tool_calls)}"
        )

    # ==================== 工具结果处理 ====================

    async def handle_tool_result(self, message: ToolResultMessage) -> None:
        """
        处理工具结果消息

        Args:
            message: 工具结果消息

        """
        conversation_id = message.request_id
        ai_message_id = message.meta["ai_message_id"]
        tool_results = message.tool_results

        # 更新缓存 - 添加工具结果
        for tool_result in tool_results:
            await conversation_cache.append_tool_result(
                conversation_id,
                tool_result.tool_call_id,
                tool_result.result,
            )

        # 持久化工具结果
        await self.persistence_storage.save_tool_results(
            conversation_id=conversation_id,
            ai_message_id=ai_message_id,
            tool_results=[
                {
                    "tool_call_id": tr.tool_call_id,
                    "success": str(tr.success),
                    "result": tr.result,
                }
                for tr in tool_results
            ],
        )

        logger.info(
            f"[{conversation_id}] Handled tool result: count={len(tool_results)}, "
        )

    # ==================== 缓存管理 ====================

    async def invalidate_cache(self, conversation_id: str) -> None:
        """使缓存失效"""
        await conversation_cache.invalidate(conversation_id)

