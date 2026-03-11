"""
In-memory implementation of Stream Event Bus.

类似 Redis Stream 的内存实现：
- 每个 Topic 维护一个消息流
- 每个消费者维护自己的消费位置
- 支持消息确认（ACK）机制
- 基于时间自动清理过期消息

Note: This implementation uses process-local storage.
Messages and consumer positions are not persisted across process restarts.
"""

import asyncio
import time
from typing import Dict, Optional
from collections import deque

from app.core.logger import logger
from app.application.interfaces.event_bus import (
    IEventBus,
    StreamMessage,
    Consumer,
)
from app.application.schema.message import BaseMessage


class MemoryEventBus(IEventBus):
    """
    In-memory Stream 事件总线实现.

    职责:
    - 管理按 Topic 划分的消息流
    - 追踪每个消费者的消费位置
    - 支持消息确认（ACK）机制
    - 自动清理过期消息

    Note: 此实现是进程本地的。进程重启后消息和消费位置会丢失。
    如需多进程部署，请使用分布式事件总线（Redis Stream、Kafka 等）。
    """

    def __init__(
        self,
        max_messages_per_topic: int = 10000,
        message_ttl: int = 3600,
        cleanup_interval: int = 60,
    ):
        """
        初始化内存事件总线

        Args:
            max_messages_per_topic: 每个 topic 保留的最大消息数量
            message_ttl: 消息保留时间（秒），默认 1 小时
            cleanup_interval: 清理任务执行间隔（秒），默认 1 分钟
        """
        # 消息流: {topic: deque[(message_id, message, timestamp)]}
        self._streams: Dict[str, deque] = {}
        # 消费者位置: {topic: {consumer: last_delivered_id}}
        self._consumer_positions: Dict[str, Dict[str, str]] = {}
        # 待确认消息: {topic: {consumer: {message_id: message}}}
        self._pending_messages: Dict[str, Dict[str, Dict[str, BaseMessage]]] = {}
        # 消息 ID 计数器: {topic: counter}
        self._message_counters: Dict[str, int] = {}
        # 锁
        self._lock = asyncio.Lock()
        self._closed = False
        # 最大消息数量
        self._max_messages_per_topic = max_messages_per_topic
        # 消息 TTL
        self._message_ttl = message_ttl
        # 清理间隔
        self._cleanup_interval = cleanup_interval

        # 用于阻塞读取的通知机制: {topic: Event}
        self._read_events: Dict[str, asyncio.Event] = {}

        # 启动清理任务
        self._cleanup_task: Optional[asyncio.Task] = None
        self._start_cleanup_task()

    def _start_cleanup_task(self):
        """启动后台清理任务"""
        if self._cleanup_task is None or self._cleanup_task.done():
            self._cleanup_task = asyncio.create_task(self._cleanup_loop())

    async def _cleanup_loop(self):
        """清理循环"""
        while not self._closed:
            try:
                await asyncio.sleep(self._cleanup_interval)
                await self._cleanup_expired_messages()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.exception(f"Cleanup task error: {e}")

    async def _cleanup_expired_messages(self):
        """清理过期消息"""
        async with self._lock:
            now = time.time()
            cutoff_time = now - self._message_ttl

            for topic, stream in list(self._streams.items()):
                original_length = len(stream)

                # 从队列头部删除过期消息
                while stream:
                    _, _, timestamp = stream[0]
                    if timestamp < cutoff_time:
                        stream.popleft()
                    else:
                        break

                removed = original_length - len(stream)
                if removed > 0:
                    logger.debug(
                        f"Cleaned up {removed} expired messages "
                        f"from topic={topic}"
                    )

    def _generate_message_id(self, topic: str) -> str:
        """
        生成消息 ID

        使用简单的计数器实现，格式为: {timestamp}-{counter}

        Args:
            topic: 消息主题

        Returns:
            消息 ID
        """
        counter = self._message_counters.get(topic, 0) + 1
        self._message_counters[topic] = counter
        timestamp = int(time.time() * 1000)
        return f"{timestamp}-{counter}"

    async def send(
        self,
        topic: str,
        message: BaseMessage,
    ) -> str:
        """
        发送消息到指定 topic

        Args:
            topic: 消息主题
            message: 消息对象

        Returns:
            生成的消息 ID
        """
        if self._closed:
            raise RuntimeError("EventBus is closed")

        async with self._lock:
            # 初始化 topic
            if topic not in self._streams:
                self._streams[topic] = deque(maxlen=self._max_messages_per_topic)
                self._consumer_positions[topic] = {}
                self._pending_messages[topic] = {}
                self._message_counters[topic] = 0
                self._read_events[topic] = asyncio.Event()

            # 生成消息 ID
            message_id = self._generate_message_id(topic)

            # 追加消息到流（带时间戳）
            self._streams[topic].append((message_id, message, time.time()))

            # 通知等待的消费者
            self._read_events[topic].set()
            self._read_events[topic].clear()

            logger.debug(
                f"Sent message to topic={topic}, "
                f"message_id={message_id}, "
                f"message_type={message.type}"
            )

            return message_id

    async def read(
        self,
        topic: str,
        consumer: str,
        count: int = 1,
        block: int = 1000,
    ) -> list[StreamMessage]:
        """
        从 topic 读取消息

        Args:
            topic: 消息主题
            consumer: 消费者名称
            count: 最多读取的消息数量
            block: 阻塞时间（毫秒），0 表示不阻塞

        Returns:
            读取到的消息列表
        """
        if self._closed:
            raise RuntimeError("EventBus is closed")

        # 等待消息（如果需要阻塞）
        if block > 0:
            deadline = time.time() + block / 1000.0
            while True:
                async with self._lock:
                    has_messages = await self._has_new_messages(topic, consumer)
                    if has_messages:
                        break
                    if time.time() >= deadline:
                        break

                # 等待新消息通知
                wait_time = max(0, deadline - time.time())
                if wait_time > 0:
                    event = self._get_or_create_read_event(topic)
                    try:
                        await asyncio.wait_for(event.wait(), timeout=wait_time)
                    except asyncio.TimeoutError:
                        break

        async with self._lock:
            return await self._do_read(topic, consumer, count)

    async def _has_new_messages(
        self,
        topic: str,
        consumer: str,
    ) -> bool:
        """
        检查是否有新消息可读

        Args:
            topic: 消息主题
            consumer: 消费者名称

        Returns:
            是否有新消息
        """
        if topic not in self._streams:
            return False

        stream = self._streams[topic]
        if not stream:
            return False

        # 获取消费者的最后读取位置
        last_id = self._consumer_positions[topic].get(consumer, "0-0")

        # 检查是否有新消息
        for message_id, _, _ in stream:
            if self._compare_message_ids(message_id, last_id) > 0:
                return True

        return False

    async def _do_read(
        self,
        topic: str,
        consumer: str,
        count: int,
    ) -> list[StreamMessage]:
        """
        执行实际的读取操作

        Args:
            topic: 消息主题
            consumer: 消费者名称
            count: 最多读取的消息数量

        Returns:
            读取到的消息列表
        """
        if topic not in self._streams:
            return []

        stream = self._streams[topic]
        if not stream:
            return []

        # 获取消费者的最后读取位置
        last_id = self._consumer_positions[topic].get(consumer, "0-0")

        # 读取新消息
        result = []
        for message_id, message, _ in stream:
            if len(result) >= count:
                break

            if self._compare_message_ids(message_id, last_id) > 0:
                # 更新消费者位置
                self._consumer_positions[topic][consumer] = message_id

                # 添加到待确认列表
                if consumer not in self._pending_messages[topic]:
                    self._pending_messages[topic][consumer] = {}
                self._pending_messages[topic][consumer][message_id] = message

                # 添加到结果
                result.append(
                    StreamMessage(
                        id=message_id,
                        topic=topic,
                        message=message,
                    )
                )

        if result:
            logger.debug(
                f"Consumer {consumer} read {len(result)} messages "
                f"from topic={topic}"
            )

        return result

    def _compare_message_ids(self, id1: str, id2: str) -> int:
        """
        比较两个消息 ID

        Args:
            id1: 消息 ID 1
            id2: 消息 ID 2

        Returns:
            -1: id1 < id2
            0: id1 == id2
            1: id1 > id2
        """
        try:
            ts1, counter1 = id1.split("-")
            ts2, counter2 = id2.split("-")
            ts1, counter1 = int(ts1), int(counter1)
            ts2, counter2 = int(ts2), int(counter2)

            if ts1 != ts2:
                return 1 if ts1 > ts2 else -1
            return 1 if counter1 > counter2 else (-1 if counter1 < counter2 else 0)
        except (ValueError, AttributeError):
            return 0

    def _get_or_create_read_event(self, topic: str) -> asyncio.Event:
        """
        获取或创建读取事件

        Args:
            topic: 消息主题

        Returns:
            异步事件对象
        """
        if topic not in self._read_events:
            self._read_events[topic] = asyncio.Event()
        return self._read_events[topic]

    async def ack(
        self,
        topic: str,
        consumer: str,
        message_id: str,
    ) -> None:
        """
        确认消息已处理

        Args:
            topic: 消息主题
            consumer: 消费者名称
            message_id: 消息 ID
        """
        async with self._lock:
            if topic not in self._pending_messages:
                return

            if consumer not in self._pending_messages[topic]:
                return

            if message_id in self._pending_messages[topic][consumer]:
                del self._pending_messages[topic][consumer][message_id]

                logger.debug(
                    f"Consumer {consumer} ACKed message_id={message_id} "
                    f"in topic={topic}"
                )

    def create_consumer(
        self,
        topic: str,
        name: str,
    ) -> Consumer:
        """
        创建消费者实例

        Args:
            topic: 消息主题
            name: 消费者名称

        Returns:
            消费者实例
        """
        return Consumer(bus=self, topic=topic, name=name)

    async def clear_topic(self, topic: str) -> None:
        """
        清除指定 topic 的所有消息

        Args:
            topic: 消息主题
        """
        async with self._lock:
            if topic in self._streams:
                self._streams[topic].clear()
                self._consumer_positions[topic].clear()
                self._pending_messages[topic].clear()
                self._message_counters[topic] = 0

            logger.info(f"Cleared topic={topic}")

    async def close(self) -> None:
        """
        关闭事件总线

        清除所有数据并防止进一步操作。
        """
        self._closed = True

        # 停止清理任务
        if self._cleanup_task and not self._cleanup_task.done():
            self._cleanup_task.cancel()
            try:
                await self._cleanup_task
            except asyncio.CancelledError:
                pass

        async with self._lock:
            self._streams.clear()
            self._consumer_positions.clear()
            self._pending_messages.clear()
            self._message_counters.clear()
            self._read_events.clear()

        logger.info("Event bus closed")

    @property
    def is_closed(self) -> bool:
        """检查事件总线是否已关闭"""
        return self._closed

    def get_stream_length(self, topic: str) -> int:
        """
        获取指定 topic 的消息数量

        Args:
            topic: 消息主题

        Returns:
            消息数量
        """
        if topic not in self._streams:
            return 0
        return len(self._streams[topic])

    def get_consumer_count(self, topic: str) -> int:
        """
        获取指定 topic 的消费者数量

        Args:
            topic: 消息主题

        Returns:
            消费者数量
        """
        if topic not in self._consumer_positions:
            return 0
        return len(self._consumer_positions[topic])

    def get_pending_count(self, topic: str, consumer: str) -> int:
        """
        获取指定消费者的待确认消息数量

        Args:
            topic: 消息主题
            consumer: 消费者名称

        Returns:
            待确认消息数量
        """
        if topic not in self._pending_messages:
            return 0
        if consumer not in self._pending_messages[topic]:
            return 0
        return len(self._pending_messages[topic][consumer])
