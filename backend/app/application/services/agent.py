"""
Agent 服务 - 处理 AI 对话任务
"""

import json
from typing import Any, List

from app.ai.agents.base import BaseAgent
from app.ai.agents.manager import AgentManager
from app.ai.context.base import Context
from app.ai.context.builder.manager import ContextBuilderManager
from app.application.interfaces.distributed_lock import IDistributedLock
from app.application.schema.message import (
    AIChunkMessage,
    ToolCallMessage,
    ToolCallItem,
    FinishMessage,
    ErrorMessage,
    AgentTaskMessage,
    BaseMessage,
)
from app.ai.llm.openai_llm import openai_llm
from app.ai.schema import ToolCall
from app.application.interfaces.event_bus import IEventBus
from app.core.logger import logger
from app.core.utils import generate_unique_consumer_name


class AgentService:
    """Agent 服务 - 监听任务流并调用 LLM 生成响应"""

    def __init__(
        self,
        event_bus: IEventBus,
        distributed_lock: IDistributedLock,
        consumer_name: str | None = None,
        lock_timeout: float = 3.0,
    ):
        """初始化 Agent 服务"""
        self.event_bus = event_bus
        self.distributed_lock = distributed_lock

        if consumer_name is None:
            consumer_name = generate_unique_consumer_name("agent_service")

        self.consumer_name = consumer_name
        self.lock_timeout = lock_timeout
        self._running = False

        self._consumer = self.event_bus.create_consumer(
            topic="task_stream",
            name=self.consumer_name
        )

        logger.info(
            f"AgentService initialized: consumer_name={consumer_name}, "
            f"lock_timeout={lock_timeout}s"
        )

    async def start(self) -> None:
        """启动 Agent 服务"""
        if self._running:
            logger.warning("Agent Service is already running")
            return

        self._running = True
        logger.info("Agent Service started, waiting for AgentTaskMessage...")

        await self._consumer.start(self._process_message)

    async def stop(self) -> None:
        """停止 Agent 服务"""
        self._running = False
        await self._consumer.stop()
        logger.info("Agent Service stopped")

    async def _process_message(self, message: BaseMessage) -> None:
        """处理任务流消息"""
        if not isinstance(message, AgentTaskMessage):
            logger.warning(f"Unexpected message type: {type(message)}, expected AgentTaskMessage")
            return

        conversation_id = message.conversation_id

        try:
            acquired = await self.distributed_lock.acquire(
                conversation_id,
                self.lock_timeout
            )

            if not acquired:
                logger.warning(
                    f"Failed to acquire lock for conversation [{conversation_id}]. "
                    f"Skipping message."
                )
                return

            try:
                # 获取 agent_name，使用安全的访问方式
                agent_name = message.meta.get("agent_name")
                if not agent_name:
                    raise ValueError(f"meta missing required field 'agent_name'. meta keys: {list(message.meta.keys())}")

                agent = await AgentManager.get_agent(agent_name)

                if not agent:
                    raise ValueError(f"Agent [{agent_name}] not found")

                # 获取 context_builder_name，使用安全的访问方式
                context_builder_name = message.meta.get("context_builder_name")
                if not context_builder_name:
                    raise ValueError(f"meta missing required field 'context_builder_name'. meta keys: {list(message.meta.keys())}")

                context_builder = await ContextBuilderManager.get_context_builder(
                    context_builder_name
                )

                if not context_builder:
                    raise ValueError("context_builder is required for processing AgentTaskMessage")
                context = await context_builder.build(message)

                await self._chat_with_agent(
                    request_id=message.request_id,
                    conversation_id=conversation_id,
                    meta=message.meta,
                    agent=agent,
                    context=context,
                )

            finally:
                await self.distributed_lock.release(conversation_id)

        except Exception as e:
            logger.error(
                f"Error processing conversation [{conversation_id}]: "
                f"{type(e).__name__}: {str(e)}"
            )
            await self._send_error(
                message.request_id,
                conversation_id,
                message.meta["ai_message_id"],
                f"Error processing conversation: {e}"
            )

    async def _chat_with_agent(
        self,
        request_id: str,
        conversation_id: str,
        meta: dict[str, Any],
        agent: BaseAgent,
        context: Context,
    ) -> None:
        """与 Agent 对话并发送响应到事件流"""

        try:
            async for response in agent.chat(
                context=context,
                llm=openai_llm,
            ):
                if response.type == "text":
                    await self._send_ai_chunk(
                        request_id,
                        conversation_id,
                        meta,
                        response.content
                    )
                elif response.type == "tool_calls":
                    await self._send_tool_calls(
                        request_id,
                        conversation_id,
                        meta,
                        response.tool_calls
                    )
                elif response.type == "finish":
                    await self._send_finish(
                        request_id,
                        conversation_id,
                        meta
                    )
        except Exception as e:
            logger.error(
                f"Error in _chat_with_agent [{conversation_id}]: "
                f"{type(e).__name__}: {str(e)}"
            )
            await self._send_error(
                request_id,
                conversation_id,
                meta["ai_message_id"],
                f"Error in _chat_with_agent: {e}"
            )

    async def _send_ai_chunk(
        self,
        request_id: str,
        conversation_id: str,
        meta: dict[str, Any],
        content: str,
    ) -> None:
        """发送 AI 文本块到事件流"""
        message = AIChunkMessage(
            request_id=request_id,
            conversation_id=conversation_id,
            content=content,
            meta=meta,
        )
        await self.event_bus.send("evt_stream", message)


    async def _send_tool_calls(
        self,
        request_id: str,
        conversation_id: str,
        meta: dict[str, Any],
        tool_calls: List[ToolCall],
    ) -> None:
        """发送工具调用到事件流"""
        if not tool_calls:
            return

        tool_call_msg = ToolCallMessage(
            request_id=request_id,
            conversation_id=conversation_id,
            tool_calls=[
                ToolCallItem(
                    id=tool_call.id,
                    name=tool_call.name,
                    arguments=json.dumps(tool_call.arguments),
                )
                for tool_call in tool_calls
            ],
            meta=meta,
        )

        await self.event_bus.send("evt_stream", tool_call_msg)

        logger.info(
            f"[{conversation_id}] Sent tool calls: count={len(tool_calls)}, "
            f"ai_message_id={meta['ai_message_id']}"
        )

    async def _send_finish(
        self,
        request_id: str,
        conversation_id: str,
        meta: dict[str, Any],
    ) -> None:
        """发送完成消息到事件流"""
        message = FinishMessage(
            request_id=request_id,
            conversation_id=conversation_id,
            meta=meta,
        )
        await self.event_bus.send("evt_stream", message)

        logger.info(
            f"[{conversation_id}] Sent finish: ai_message_id={meta['ai_message_id']}"
        )

    async def _send_error(
        self,
        request_id: str,
        conversation_id: str,
        ai_message_id: str,
        error: str,
    ) -> None:
        """发送错误消息到事件流"""
        message = ErrorMessage(
            request_id=request_id,
            conversation_id=conversation_id,
            error_message=error,
            meta={"ai_message_id": ai_message_id},
        )
        await self.event_bus.send("evt_stream", message)

        logger.error(f"[{conversation_id}] Sent error: {error}")
