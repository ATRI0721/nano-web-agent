"""
消息编排服务 - 协调命令流和事件流的消息处理
"""

from typing import Optional

from app.application.schema.message import (
    UserInputMessage,
    ToolCallMessage,
    ToolResultMessage,
    FinishMessage,
    BaseMessage,
    AgentTaskMessage,
    ToolExecutionMessage,
    AIChunkMessage,
    ErrorMessage,
    TriggerType,
)
from app.application.interfaces import IAIChunkBuffer, IEventBus
from app.core.utils import generate_unique_consumer_name, generate_uuid
from app.core.logger import logger
from app.infrastructure import ConversationStorage


class MessageOrchestrationService:
    """消息编排服务 - 管理消息流的持久化和转发"""

    def __init__(
        self,
        event_bus: IEventBus,
        chunk_buffer: IAIChunkBuffer,
        conversation_storage: ConversationStorage,
        consumer_name: str | None = None,
    ):
        """初始化消息编排服务"""
        self.event_bus = event_bus
        self.storage = conversation_storage
        self.chunk_buffer = chunk_buffer

        if consumer_name is None:
            consumer_name = generate_unique_consumer_name("orchestration_service")

        self.consumer_name_prefix = consumer_name
        self.running = False

        self._cmd_consumer = self.event_bus.create_consumer(
            topic="cmd_stream",
            name=f"{self.consumer_name_prefix}-cmd"
        )

        self._evt_consumer = self.event_bus.create_consumer(
            topic="evt_stream",
            name=f"{self.consumer_name_prefix}-evt"
        )

        logger.info(
            f"MessageOrchestrationService initialized: consumer_name_prefix={consumer_name}"
        )

    async def start(self):
        """启动消息编排服务"""
        logger.info("启动 MessageOrchestrationService...")
        self.running = True

        await self._cmd_consumer.start(
            handler=self._handle_cmd_stream_message,
            count=1,
            block=1000,
        )

        await self._evt_consumer.start(
            handler=self._handle_evt_stream_message,
            count=1,
            block=1000,
        )

        logger.info("MessageOrchestrationService started")

    async def stop(self):
        """停止消息编排服务"""
        logger.info("停止 MessageOrchestrationService...")
        self.running = False

        if self._cmd_consumer:
            await self._cmd_consumer.stop()
        if self._evt_consumer:
            await self._evt_consumer.stop()

        logger.info("MessageOrchestrationService stopped")

    async def _handle_cmd_stream_message(self, message: BaseMessage):
        """分发命令流消息"""
        try:
            if isinstance(message, UserInputMessage):
                await self._handle_user_input(message)
            elif isinstance(message, ToolResultMessage):
                await self._handle_tool_result(message)
            else:
                logger.warning(f"Unknown message type in cmd_stream: {message.type}")
        except Exception as e:
            logger.exception(f"[{message.request_id}] Error handling cmd_stream message: {e}")

    async def _handle_evt_stream_message(self, message: BaseMessage):
        """分发事件流消息"""
        try:
            if isinstance(message, AIChunkMessage):
                await self._handle_ai_chunk(message)
            elif isinstance(message, ToolCallMessage):
                await self._handle_tool_call(message)
            elif isinstance(message, FinishMessage):
                await self._handle_finish(message)
            elif isinstance(message, ErrorMessage):
                await self._handle_error(message)
            else:
                logger.warning(f"Unknown message type in evt_stream: {message.type}")
        except Exception as e:
            logger.exception(f"[{message.request_id}] Error handling evt_stream message: {e}")

    async def _handle_user_input(self, message: UserInputMessage):
        """处理用户输入消息"""
        conversation_id = message.conversation_id
        ai_message_id = generate_uuid()

        await self.storage.save_message(
            conversation_id=conversation_id,
            message_id=message.user_message_id,
            role="user",
            content=message.content,
        )

        meta = message.meta.copy()
        meta["ai_message_id"] = ai_message_id
        agent_task = AgentTaskMessage(
            request_id=conversation_id,
            conversation_id=conversation_id,
            trigger_type=TriggerType.USER_INPUT,
            meta=meta,
        )
        await self.event_bus.send("task_stream", agent_task)

        await self.event_bus.send(f"resp_stream:{conversation_id}", agent_task)

        logger.info(
            f"[{conversation_id}] Saved user message and sent agent task, "
            f"ai_message_id={ai_message_id}"
        )

    async def _handle_ai_chunk(self, message: AIChunkMessage):
        """处理 AI 文本块消息"""
        await self.chunk_buffer.append_ai_chunk(
            message.meta["ai_message_id"],
            message.content or "",
        )

        await self.event_bus.send(f"resp_stream:{message.request_id}", message)

    async def _handle_tool_call(
        self,
        message: ToolCallMessage,
    ):
        """处理工具调用消息"""
        conversation_id = message.conversation_id
        ai_message_id = message.meta["ai_message_id"]
        tool_calls = message.tool_calls

        content = await self.chunk_buffer.get_and_clear_ai_chunks(ai_message_id)

        await self.storage.handle_tool_call(message, content)

        tool_execution = ToolExecutionMessage(
            request_id=message.request_id,
            conversation_id=conversation_id,
            tool_calls=tool_calls,
            meta=message.meta,
        )

        await self.event_bus.send("tool_exec_stream", tool_execution)

        await self.event_bus.send(f"resp_stream:{conversation_id}", message)

        logger.info(
            f"[{conversation_id}] Saved tool calls and sent tool execution, "
            f"count={len(tool_calls)}, ai_message_id={ai_message_id}"
        )

    async def _handle_finish(self, message: FinishMessage):
        """处理完成消息"""
        conversation_id = message.conversation_id
        ai_message_id = message.meta["ai_message_id"]

        content = await self.chunk_buffer.get_and_clear_ai_chunks(ai_message_id)

        logger.debug(
            f"[{conversation_id}] Finish handler: ai_message_id={ai_message_id}, "
            f"content_length={len(content)}, content_preview={content[:50] if content else '(empty)'}"
        )

        await self.storage.save_message(
            conversation_id=conversation_id,
            message_id=ai_message_id,
            role="assistant",
            content=content,
            message_type="finish",
        )

        await self.event_bus.send(f"resp_stream:{conversation_id}", message)

        logger.info(
            f"[{conversation_id}] Saved AI message on finish, "
            f"ai_message_id={message.meta['ai_message_id']}, content_length={len(content)}"
        )

    async def _handle_tool_result(self, message: ToolResultMessage):
        """处理工具结果消息"""
        conversation_id = message.conversation_id

        await self.storage.handle_tool_result(message)

        new_ai_message_id = generate_uuid()

        meta = message.meta.copy()
        meta["ai_message_id"] = new_ai_message_id

        agent_task = AgentTaskMessage(
            request_id=conversation_id,
            conversation_id=conversation_id,
            trigger_type=TriggerType.TOOL_RESULT,
            meta=meta,
        )
        await self.event_bus.send("task_stream", agent_task)

        await self.event_bus.send(f"resp_stream:{conversation_id}", message)

        await self.event_bus.send(f"resp_stream:{conversation_id}", agent_task)

        logger.info(
            f"[{conversation_id}] Saved tool results and sent new agent task, "
            f"count={len(message.tool_results)}, new_ai_message_id={new_ai_message_id}"
        )

    async def _handle_error(self, message: ErrorMessage):
        """处理错误消息"""
        conversation_id = message.conversation_id

        await self.event_bus.send(f"resp_stream:{conversation_id}", message)

        logger.error(
            f"[{conversation_id}] Error message received: "
            f"code={message.error_code}, message={message.error_message}"
        )
