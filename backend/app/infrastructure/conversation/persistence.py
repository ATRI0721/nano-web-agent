"""
异步持久化服务

核心机制:
- 内部维护一个 ConcurrentDictionary<ConversationId, TaskQueue>
- 确保同一个会话的写入操作串行化
- 处理实际的数据库连接和事务
"""

import asyncio
import time
from collections import OrderedDict
from typing import Optional

from app.core.logger import logger
from app.database.db import get_async_session
from app.database.schema import Conversation, Message, ToolCall


class ConversationTaskQueue:
    """
    单个会话的任务队列
    确保同一会话的写入操作串行化
    """

    def __init__(self, conversation_id: str):
        self.conversation_id = conversation_id
        self._queue: asyncio.Queue = asyncio.Queue()
        self._task: Optional[asyncio.Task] = None
        self._running = False
        self._last_active = time.time()  # 最后活跃时间

    async def start(self):
        """启动队列处理任务"""
        if self._running:
            return
        self._running = True
        self._task = asyncio.create_task(self._process_queue())

    async def stop(self):
        """停止队列处理任务"""
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass

    async def put(self, coro):
        """将协程放入队列等待执行"""
        self._last_active = time.time()  # 更新活跃时间
        await self._queue.put(coro)

    async def _process_queue(self):
        """处理队列中的任务"""
        while self._running:
            try:
                coro = await asyncio.wait_for(self._queue.get(), timeout=1.0)
                await coro
                self._queue.task_done()
            except asyncio.TimeoutError:
                continue
            except asyncio.CancelledError:
                break
            except Exception:
                logger.exception(
                    f"Error processing task for conversation {self.conversation_id}"
                )

    async def join(self):
        """等待队列中所有任务完成"""
        await self._queue.join()


class AsyncPersistenceStorage:
    """
    异步持久化服务

    核心机制:
    - 维护 ConversationId -> TaskQueue 的映射
    - 每个会话的写入操作串行化
    - 提供简单的同步接口供外部调用
    """

    def __init__(
        self,
    ):
        """
        Initialize AsyncPersistenceStorage.
        """
        self._queues: OrderedDict[str, ConversationTaskQueue] = OrderedDict()
        self._lock = asyncio.Lock()
        self._idle_timeout = 600  # 空闲超时时间（秒），默认10分钟
        self._cleanup_task: Optional[asyncio.Task] = None
        self._running = False

        logger.info("AsyncPersistenceStorage initialized")

    def _get_or_create_queue(self, conversation_id: str) -> ConversationTaskQueue:
        """获取或创建会话队列"""
        if conversation_id in self._queues:
            # 移到末尾（LRU）
            self._queues.move_to_end(conversation_id)
            return self._queues[conversation_id]

        # 创建新队列并确保只启动一次
        queue = ConversationTaskQueue(conversation_id)
        self._queues[conversation_id] = queue

        # 确保队列已启动（如果还没启动）
        # 注意：需要在添加到_queues后再启动，避免并发问题
        if not queue._running:
            asyncio.create_task(queue.start())

        return queue

    async def _execute_in_queue(self, conversation_id: str, coro):
        """在会话队列中执行协程"""
        queue = self._get_or_create_queue(conversation_id)
        await queue.put(coro)

    # ==================== 对外暴露的同步接口 ====================

    async def save_message(
        self,
        message: Message,
    ) -> None:
        """
        保存消息到数据库（统一的消息保存接口）

        Args:
            message: 待保存的消息对象
        """
        async def _save():
            async with get_async_session() as session:
                session.add(message)

        return await self._execute_in_queue(message.conversation_id, _save())

    async def save_tool_calls(
        self,
        conversation_id: str,
        ai_message_id: str,
        tool_calls: list[dict[str, str]],
    ) -> None:
        """
        保存工具调用到数据库

        Returns:
            True if successful, False otherwise
        """
        async def _save():
            # 保存ToolCall记录
            async with get_async_session() as session:
                for tc in tool_calls:
                    tool_call = ToolCall(
                        tool_call_id=tc["id"],
                        name=tc["name"],
                        arguments=tc["arguments"],
                        message_id=ai_message_id,
                        status="pending",
                    )
                    session.add(tool_call)

                await session.commit()

        return await self._execute_in_queue(conversation_id, _save())


    async def save_tool_results(
        self,
        conversation_id: str,
        ai_message_id: str,
        tool_results: list[dict[str, str]],
    ) -> None:
        """
        保存工具结果到数据库

        Returns:
            (success, new_ai_message_id, agent_name, context_builder_name, meta)
        """
        async def _save():
            async with get_async_session() as session:
                # 获取AI消息
                ai_message = await session.get(Message, ai_message_id)
                if not ai_message:
                    logger.warning(
                        f"[{conversation_id}] AI message not found: {ai_message_id}, skipping tool results save"
                    )
                    return

                # 更新ToolCall状态
                tool_call_map = {tc.tool_call_id: tc for tc in ai_message.tool_calls}

                for tr in tool_results:
                    tool_call_id = tr["tool_call_id"]
                    success = tr["success"]
                    result = tr["result"]

                    status = "success" if success else "failure"
                    tool_call = tool_call_map.get(tool_call_id)
                    if tool_call:
                        tool_call.status = status
                        tool_call.error = None if success else result
                        session.add(tool_call)

                await session.commit()

        return await self._execute_in_queue(conversation_id, _save())

    async def _cleanup_idle_queues(self):
        """定期清理空闲的队列"""
        while self._running:
            try:
                await asyncio.sleep(60)  # 每分钟检查一次
                current_time = time.time()

                async with self._lock:
                    # 找出需要清理的队列
                    idle_queues = []
                    for conv_id, queue in list(self._queues.items()):
                        # 检查队列是否空闲且超过超时时间
                        if (queue._queue.empty() and
                            current_time - queue._last_active > self._idle_timeout):
                            idle_queues.append(conv_id)

                    # 清理空闲队列
                    for conv_id in idle_queues:
                        queue = self._queues.pop(conv_id)
                        await queue.stop()
                        await queue.join()
                        logger.info(f"Cleaned up idle queue for conversation: {conv_id}")

            except asyncio.CancelledError:
                break
            except Exception:
                logger.exception("Error during idle queue cleanup")

    async def cleanup_queue(self, conversation_id: str):
        """清理会话队列"""
        async with self._lock:
            if conversation_id in self._queues:
                queue = self._queues.pop(conversation_id)
                await queue.stop()
                await queue.join()

    async def start(self):
        """启动持久化服务"""
        if self._running:
            return
        self._running = True
        # 启动清理任务
        self._cleanup_task = asyncio.create_task(self._cleanup_idle_queues())
        logger.info("AsyncPersistenceService started")

    async def stop(self):
        """停止持久化服务"""
        logger.info("Stopping AsyncPersistenceService...")
        self._running = False

        # 停止清理任务
        if self._cleanup_task:
            self._cleanup_task.cancel()
            try:
                await self._cleanup_task
            except asyncio.CancelledError:
                pass

        # 停止所有队列
        async with self._lock:
            for queue in self._queues.values():
                await queue.stop()
            self._queues.clear()
