"""
Stream模式事件总线接口
基于topic的流式消息传递，支持ACK确认和消息持久化
"""

from abc import ABC, abstractmethod
import asyncio
from typing import Callable, Optional, TypeVar
from collections.abc import Awaitable
from dataclasses import dataclass

from app.application.schema.message import BaseMessage
from app.core.logger import logger


T = TypeVar("T", bound=BaseMessage)

ConsumerHandler = Callable[[BaseMessage], Awaitable[None]]
"""消费者处理函数类型"""


@dataclass
class StreamMessage:
    """Stream消息包装"""
    id: str
    topic: str
    message: BaseMessage


class Consumer:
    """Stream消费者，从topic消费消息"""

    def __init__(
        self,
        bus: "IEventBus",
        topic: str,
        name: str,
    ):
        self.bus = bus
        self.topic = topic
        self.name = name
        self._running = False
        self._worker_task: Optional[asyncio.Task] = None
        self._handler: Optional[ConsumerHandler] = None

    async def ack(self, message_id: str) -> None:
        """确认消息已处理"""
        await self.bus.ack(self.topic, self.name, message_id)

    async def start(
        self,
        handler: ConsumerHandler,
        count: int = 1,
        block: int = 1000,
    ) -> None:
        """启动消费者"""
        if self._running:
            return

        self._handler = handler
        self._running = True
        self._worker_task = asyncio.create_task(
            self._run_loop(count=count, block=block)
        )
        logger.info(f"Consumer [{self.name}] started for topic [{self.topic}].")

    async def stop(self) -> None:
        """停止消费者"""
        self._running = False
        if self._worker_task:
            self._worker_task.cancel()
            try:
                await self._worker_task
            except asyncio.CancelledError:
                pass

        logger.info(f"Consumer [{self.name}] stopped.")

    async def _run_loop(self, count: int = 1, block: int = 1000) -> None:
        """消费主循环"""
        while self._running:
            try:
                # 从stream读取消息
                stream_messages = await self.bus.read(
                    topic=self.topic,
                    consumer=self.name,
                    count=count,
                    block=block,
                )

                for stream_msg in stream_messages:
                    if self._handler:
                        try:
                            await self._handler(stream_msg.message)
                            # 处理成功后自动ACK
                            await self.ack(stream_msg.id)
                        except Exception as e:
                            logger.exception(
                                f"[{self.name}] Error handling message "
                                f"{stream_msg.id}: {e}"
                            )

            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.exception(f"[{self.name}] Consumer loop error: {e}")
                await asyncio.sleep(1)



class IEventBus(ABC):
    """事件总线接口，提供基于topic的流式消息传递"""

    @abstractmethod
    async def send(
        self,
        topic: str,
        message: "BaseMessage",
    ) -> str:
        """发送消息到指定topic"""
        pass

    @abstractmethod
    async def read(
        self,
        topic: str,
        consumer: str,
        count: int = 1,
        block: int = 1000,
    ) -> list[StreamMessage]:
        """从topic读取消息"""
        pass

    @abstractmethod
    async def ack(
        self,
        topic: str,
        consumer: str,
        message_id: str,
    ) -> None:
        """确认消息已处理"""
        pass

    @abstractmethod
    def create_consumer(
        self,
        topic: str,
        name: str,
    ) -> Consumer:
        """创建消费者实例"""
        pass

    @abstractmethod
    async def clear_topic(self, topic: str) -> None:
        """清除指定topic的所有消息"""
        pass

    async def close(self) -> None:
        """关闭事件总线"""
        pass
