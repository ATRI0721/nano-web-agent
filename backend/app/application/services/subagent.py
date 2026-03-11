"""
子代理服务 - 管理子代理的创建、执行和结果收集
"""

import asyncio
import json
from datetime import datetime
from typing import Any, Optional
from app.application.interfaces.cache import ICache
from app.application.interfaces.conversation_storage import IConversationStorage
from app.application.interfaces.distributed_lock import IDistributedLock
from app.application.interfaces.event_bus import IEventBus
from app.application.schema.message import UserInputMessage, FinishMessage, BaseMessage
from app.core.config import config
from app.core.logger import logger
from app.core.utils import generate_unique_consumer_name, generate_uuid

from app.database.schema import Conversation
from app.database.db import get_async_session



class SubagentService:
    """子代理服务 - 管理子代理生命周期和结果"""

    def __init__(
        self,
        event_bus: IEventBus,
        distributed_lock: IDistributedLock,
        conversation_storage: IConversationStorage,
        cache: ICache,
        consumer_name: str | None = None,
    ):
        """初始化子代理服务"""
        self.event_bus = event_bus
        self.distributed_lock = distributed_lock
        self.conversation_storage = conversation_storage
        self.cache = cache
        self.consumer_name = consumer_name or generate_unique_consumer_name("subagent_service")
        self._running = False

        self._consumer = self.event_bus.create_consumer(
            topic="evt_stream",
            name=self.consumer_name
        )

        self._CACHE_KEY_PREFIX = "subagent:"
        self._PHASE_KEY = f"{self._CACHE_KEY_PREFIX}phase"
        self._PENDING_RESULTS_KEY = f"{self._CACHE_KEY_PREFIX}pending_results"

    async def start(self) -> None:
        """启动子代理服务"""
        if self._running:
            logger.warning("SubagentService is already running")
            return

        await self.conversation_storage.start()

        self._running = True
        logger.info("SubagentService started, listening to events...")


        await self._consumer.start(self._handle_message)


    async def stop(self) -> None:
        """停止子代理服务"""
        if self._consumer:
            await self._consumer.stop()
        self._running = False
        logger.info("SubagentService stopped")

    async def _handle_message(self, message: BaseMessage) -> None:
        """消息处理入口"""
        try:
            if isinstance(message, FinishMessage):
                # 检查是否是 subagent conversation
                is_subagent = message.meta.get("is_subagent", False)
                if not is_subagent:
                    # 不是 subagent conversation，忽略
                    return

                await self._handle_subagent_finish(message)
        except Exception as e:
            logger.exception(f"Error handling message: {e}")

    async def _handle_subagent_finish(
        self,
        finish_message: FinishMessage,
    ) -> None:
        """处理子代理完成消息（两阶段处理）"""
        subagent_conversation_id = finish_message.conversation_id

        lock_key = f"subagent:finish:{subagent_conversation_id}"
        acquired = await self.distributed_lock.acquire(lock_key, timeout=10.0)

        if not acquired:
            logger.warning(f"Failed to acquire lock for {subagent_conversation_id}")
            return

        try:
            needs_summary = finish_message.meta.get("needs_summary", True)

            phase = await self._get_phase(subagent_conversation_id)

            if phase == 1:
                await self._handle_first_finish(subagent_conversation_id, needs_summary)
            elif phase == 2:
                await self._handle_second_finish(subagent_conversation_id, needs_summary)
        finally:
            await self.distributed_lock.release(lock_key)

    async def _handle_first_finish(
        self,
        subagent_conversation_id: str,
        needs_summary: bool = True,
    ) -> None:
        """第一次完成 - 请求摘要"""
        logger.info(f"[{subagent_conversation_id}] First finish - requesting summary")

        await self._set_phase(subagent_conversation_id, 2)

        # 获取子代理的 agent_name 和 context_builder_name
        agent_name = await self._get_subagent_agent_name()
        context_builder_name = await self._get_subagent_context_builder_name()

        user_message_id = generate_uuid()

        summary_message = UserInputMessage(
            request_id=user_message_id,
            conversation_id=subagent_conversation_id,
            content="请简要总结你完成的工作和主要结果。",
            user_message_id=user_message_id,
            meta={
                "agent_name": agent_name,
                "context_builder_name": context_builder_name,
                "is_subagent": True,
                "is_summary_request": True,
                "needs_summary": needs_summary,
            },
        )

        await self.event_bus.send("cmd_stream", summary_message)

    async def _handle_second_finish(
        self,
        subagent_conversation_id: str,
        needs_summary: bool = True,
    ) -> None:
        """第二次完成 - 存储结果"""
        logger.info(f"[{subagent_conversation_id}] Second finish - storing result")

        if not needs_summary:
            logger.info(f"[{subagent_conversation_id}] Skipping summary (needs_summary=False)")
            return

        summary = await self._get_subagent_summary(subagent_conversation_id)

        parent_conversation_id = await self._get_parent_conversation_id(subagent_conversation_id)
        if not parent_conversation_id:
            logger.error(f"Cannot find parent conversation for {subagent_conversation_id}")
            return

        result = {
            "subagent_conversation_id": subagent_conversation_id,
            "summary": summary,
            "status": "completed",
            "created_at": datetime.now().isoformat(),
            "completed_at": datetime.now().isoformat(),
        }

        await self._add_pending_result(parent_conversation_id, result)

        logger.info(f"[{subagent_conversation_id}] Result stored successfully")

    async def spawn_subagent(
        self,
        parent_conversation_id: str,
        task_description: str,
        agent_name: str = "subagent",
        context_builder_name: str = "default",
        meta: dict[str, Any] | None = None,
        needs_summary: bool = True,
    ) -> str:
        """派生子代理"""
        async with get_async_session() as session:
            subagent_conversation = Conversation(
                title=f"Subagent: {task_description[:30]}",
                agent_name=agent_name,
                context_builder_name=context_builder_name,
                user_id=config.SYSTEM_USER_ID,
                meta=json.dumps({
                    "parent_conversation_id": parent_conversation_id,
                    "is_subagent": True,
                    **(meta or {}),
                }),
            )
            session.add(subagent_conversation)
            await session.commit()
            await session.refresh(subagent_conversation)

            subagent_conversation_id = subagent_conversation.id

        await self._set_phase(subagent_conversation_id, 1)

        user_message = UserInputMessage(
            request_id=subagent_conversation_id,
            conversation_id=subagent_conversation_id,
            content=task_description,
            user_message_id=generate_uuid(),
            meta={
                "agent_name": agent_name,
                "context_builder_name": context_builder_name,
                "is_subagent": True,
                "parent_conversation_id": parent_conversation_id,
                "needs_summary": needs_summary,
            },
        )

        await self.event_bus.send("cmd_stream", user_message)

        logger.info(
            f"Spawned subagent: {subagent_conversation_id} for parent: {parent_conversation_id}"
        )

        return subagent_conversation_id

    async def get_subagent_result(
        self,
        parent_conversation_id: str,
    ) -> list[dict[str, Any]]:
        """获取父对话的所有子代理结果"""
        results = await self._get_pending_results(parent_conversation_id)

        if not results:
            return []

        for result in results:
            subagent_id = result["subagent_conversation_id"]
            summary = result["summary"]

            content = f"Subagent {subagent_id} completed with summary: {summary}"
            await self.conversation_storage.save_message(
                parent_conversation_id,
                generate_uuid(),
                "system",
                content,
            )

        await self._clear_pending_results(parent_conversation_id)

        return results

    async def wait_for_subagent(
        self,
        subagent_conversation_id: str,
        parent_conversation_id: str,
        timeout: float = 300.0,
    ) -> dict[str, Any]:
        """阻塞等待子代理完成"""
        start_time = asyncio.get_event_loop().time()

        while True:
            elapsed = asyncio.get_event_loop().time() - start_time
            if elapsed > timeout:
                raise TimeoutError(f"Subagent {subagent_conversation_id} timeout after {timeout}s")

            results = await self._get_pending_results(parent_conversation_id)
            target_result = None

            for result in results:
                if result["subagent_conversation_id"] == subagent_conversation_id:
                    target_result = result
                    break

            if target_result:
                await self._remove_pending_result(parent_conversation_id, subagent_conversation_id)
                return target_result

            await asyncio.sleep(0.5)

    async def _get_phase(self, conversation_id: str) -> int:
        """获取当前阶段"""
        key = f"{self._PHASE_KEY}:{conversation_id}"
        value = await self.cache.get(key)
        return int(value) if value else 1

    async def _set_phase(self, conversation_id: str, phase: int) -> None:
        """设置当前阶段"""
        key = f"{self._PHASE_KEY}:{conversation_id}"
        await self.cache.set(key, str(phase), ex=3600)

    async def _get_parent_conversation_id(self, subagent_conversation_id: str) -> Optional[str]:
        """获取子代理的父对话 ID"""
        async with get_async_session() as session:
            subagent = await session.get(Conversation, subagent_conversation_id)
            if subagent and subagent.meta:
                try:
                    meta = json.loads(subagent.meta)
                    return meta.get("parent_conversation_id")
                except json.JSONDecodeError:
                    pass
        return None

    async def _get_subagent_agent_name(self) -> str:
        """获取子代理的 agent_name（固定使用 subagent）"""
        return "subagent"

    async def _get_subagent_context_builder_name(self) -> str:
        """获取子代理的 context_builder_name（固定使用 default）"""
        return "default"

    async def _get_subagent_summary(self, conversation_id: str) -> str:
        """获取子代理的摘要内容"""
        messages = await self.conversation_storage.get_conversation(conversation_id)
        if messages:
            for msg in reversed(messages):
                if msg.role == "assistant":
                    return msg.content
        return "Subagent task completed (no summary available)"

    async def _add_pending_result(self, parent_conversation_id: str, result: dict[str, Any]) -> None:
        """添加待处理结果"""
        key = f"{self._PENDING_RESULTS_KEY}:{parent_conversation_id}"
        await self.cache.rpush(key, json.dumps(result))
        await self.cache.expire(key, 3600)

    async def _get_pending_results(self, parent_conversation_id: str) -> list[dict[str, Any]]:
        """获取所有待处理结果"""
        key = f"{self._PENDING_RESULTS_KEY}:{parent_conversation_id}"
        results = []
        length = await self.cache.llen(key)
        for i in range(length):
            value = await self.cache.lindex(key, i)
            if value:
                results.append(json.loads(value))
        return results

    async def _remove_pending_result(self, parent_conversation_id: str, subagent_conversation_id: str) -> None:
        """删除指定的待处理结果"""
        key = f"{self._PENDING_RESULTS_KEY}:{parent_conversation_id}"
        results = await self._get_pending_results(parent_conversation_id)
        filtered_results = [r for r in results if r["subagent_conversation_id"] != subagent_conversation_id]
        await self.cache.delete(key)
        for result in filtered_results:
            await self.cache.rpush(key, json.dumps(result))
        if filtered_results:
            await self.cache.expire(key, 3600)

    async def _clear_pending_results(self, parent_conversation_id: str) -> None:
        """清空待处理结果列表"""
        key = f"{self._PENDING_RESULTS_KEY}:{parent_conversation_id}"
        await self.cache.delete(key)
