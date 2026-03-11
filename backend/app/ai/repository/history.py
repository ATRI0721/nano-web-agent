"""基于 Redis 和数据库的对话历史存储实现"""

from redis.asyncio import Redis
from redis.exceptions import RedisError
import json
import asyncio

from app.ai.schema import AgentMessage, deserialize_messages, db_to_agent_schema
from app.core.config import config
from app.core.logger import logger
from app.database.db import get_async_session
from app.database.schema import Conversation
from app.ai.repository.schema import HistoryRepository


# 缓存键前缀
CONVERSATION_KEY_PREFIX = "conv:"
CONVERSATION_TTL = 3600  # 1小时


class RedisHistoryRepository(HistoryRepository):
    """基于 Redis 的对话历史存储，提供缓存功能"""

    def __init__(self):
        """初始化 RedisHistoryRepository，建立 Redis 连接和数据库回退仓库"""
        self.redis = Redis.from_url(
            config.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
        )
        self._db_repo = DBHistoryRepository()

    async def get_history(self, conversation_id: str) -> list[AgentMessage]:
        """获取对话历史

        优先从 Redis 缓存获取，如果缓存不存在或损坏，则从数据库获取。

        Args:
            conversation_id: 对话ID

        Returns:
            消息列表

        Raises:
            ValueError: conversation_id 为空时
            RedisError: Redis 连接错误时
        """
        if not conversation_id:
            raise ValueError("Conversation ID required")

        cache_key = f"{CONVERSATION_KEY_PREFIX}{conversation_id}"

        # 尝试从 Redis 缓存获取
        try:
            cached_data = await self.redis.get(cache_key)
            if cached_data is not None:
                try:
                    history_dict = json.loads(cached_data)
                    history = deserialize_messages(history_dict)
                    return history
                except json.JSONDecodeError as e:
                    logger.error(f"JSON decode error for conversation {conversation_id}: {e}")
                    # 删除损坏的缓存
                    try:
                        await self.redis.delete(cache_key)
                    except RedisError as delete_error:
                        logger.error(f"Failed to delete corrupted cache: {delete_error}")
        except RedisError as e:
            logger.error(f"Redis error while getting cache for conversation {conversation_id}: {e}")

        # 从数据库获取（缓存未命中时）
        try:
            history = await self._db_repo.get_history(conversation_id)

            # 将结果存储到缓存
            try:
                history_dict = [msg.to_dict() for msg in history]
                await self.redis.setex(cache_key, CONVERSATION_TTL, json.dumps(history_dict))
            except (RedisError, TypeError) as e:
                logger.error(f"Failed to cache conversation {conversation_id}: {e}")

            return history
        except Exception as e:
            logger.error(f"Database error while retrieving conversation {conversation_id}: {e}")
            raise

class DBHistoryRepository(HistoryRepository):
    """基于数据库的对话历史存储，作为 Redis 缓存的后备数据源"""

    async def get_history(self, conversation_id: str) -> list[AgentMessage]:
        """从数据库获取对话历史

        Args:
            conversation_id: 对话ID

        Returns:
            消息列表

        Raises:
            ValueError: conversation_id 为空或对话不存在时
        """
        if not conversation_id:
            raise ValueError("Conversation ID required")

        async with get_async_session() as session:
            conversation = await session.get(Conversation, conversation_id)

            if conversation is None:
                raise ValueError(f"Conversation not found: {conversation_id}")

            # 转换为 agent schema 格式
            history = db_to_agent_schema(conversation.messages)

            return history
