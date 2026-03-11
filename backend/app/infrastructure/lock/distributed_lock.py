"""
使用 Redis 的分布式锁实现
确保对同一会话的并发请求串行化处理
"""

import asyncio
import uuid
from typing import Optional, Dict

from redis.asyncio import Redis
from app.application.interfaces import IDistributedLock
from app.core.config import config
from app.core.logger import logger


# 锁键前缀
CONVERSATION_LOCK_PREFIX = "lock:conv:"
DEFAULT_LOCK_TTL = 300  # 5分钟
DEFAULT_LOCK_RETRY_DELAY = 0.1  # 100毫秒


class DistributedLock(IDistributedLock):
    """
    使用 Redis 的分布式锁管理器

    职责:
    - 提供跨进程的锁机制
    - 支持锁的超时和重试
    - 确保同一会话的串行处理

    注意:
    - 使用 Redis SET NX EX 命令实现锁的原子性获取
    - 使用 Lua 脚本确保只释放自己持有的锁
    - ⚠️ 第47-49行存在严重的并发安全问题: _active_locks 字典没有加锁保护
    """

    def __init__(
        self,
        default_ttl: int = DEFAULT_LOCK_TTL,
        default_retry_delay: float = DEFAULT_LOCK_RETRY_DELAY,
    ):
        """
        初始化分布式锁管理器

        参数:
            default_ttl: 默认锁超时时间（秒）
            default_retry_delay: 获取锁失败时的重试延迟（秒）
        """
        self.redis = Redis.from_url(
            config.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
        )
        self.default_ttl = default_ttl
        self.default_retry_delay = default_retry_delay
        # ⚠️ 严重问题: 此字典在多协程环境下没有加锁保护
        # 第86-90行写入，第149行和第160行删除，第200-203行读取
        # 可能导致 KeyError 或数据不一致
        self._active_locks: Dict[str, Dict] = (
            {}
        )  # conversation_id -> {lock_key, lock_value, locked}

    async def acquire(
        self,
        conversation_id: str,
        timeout: Optional[float] = None,
        ttl: Optional[int] = None,
    ) -> bool:
        """
        为给定会话获取锁

        参数:
            conversation_id: 要锁定的会话 ID
            timeout: 等待锁的最大时间（None = 永远等待）
            ttl: 锁的 TTL（秒）（如果未提供则使用默认值）

        返回:
            如果获取了锁返回 True，如果达到超时返回 False
        """
        lock_key = f"{CONVERSATION_LOCK_PREFIX}{conversation_id}"
        lock_value = str(uuid.uuid4())
        lock_ttl = ttl or self.default_ttl
        retry_delay = self.default_retry_delay
        start_time = asyncio.get_event_loop().time()

        logger.debug(f"尝试获取锁: conversation_id={conversation_id}")

        while True:
            # 使用 SET NX EX 尝试获取锁
            acquired = await self.redis.set(
                lock_key,
                lock_value,
                nx=True,
                ex=lock_ttl,
            )

            if acquired:
                # ⚠️ 此处写入 _active_locks 字典，但没有锁保护
                self._active_locks[conversation_id] = {
                    "lock_key": lock_key,
                    "lock_value": lock_value,
                    "locked": True,
                }
                logger.debug(
                    f"锁已获取: conversation_id={conversation_id}, "
                    f"lock_value={lock_value[:8]}..."
                )
                return True

            # 检查超时
            if timeout is not None:
                elapsed = asyncio.get_event_loop().time() - start_time
                if elapsed >= timeout:
                    logger.debug(
                        f"锁获取超时: conversation_id={conversation_id}, "
                        f"waited={elapsed:.2f}秒"
                    )
                    return False

            # 重试前等待
            await asyncio.sleep(retry_delay)

    async def release(self, conversation_id: str) -> bool:
        """
        释放给定会话的锁

        参数:
            conversation_id: 要解锁的会话 ID

        返回:
            如果锁被释放返回 True，否则返回 False
        """
        lock_info = self._active_locks.get(conversation_id)

        if not lock_info:
            logger.warning(
                f"尝试释放不存在的锁: conversation_id={conversation_id}"
            )
            return False

        if not lock_info["locked"]:
            logger.warning(
                f"尝试释放未锁定的锁: conversation_id={conversation_id}"
            )
            return False

        # Lua 脚本: 仅在值匹配时删除（防止意外删除）
        lua_script = """
        if redis.call("get", KEYS[1]) == ARGV[1] then
            return redis.call("del", KEYS[1])
        else
            return 0
        end
        """

        result = await self.redis.eval(
            lua_script, 1, lock_info["lock_key"], lock_info["lock_value"]
        )

        if result == 1:
            lock_info["locked"] = False
            # ⚠️ 此处删除 _active_locks 字典项，但没有锁保护
            del self._active_locks[conversation_id]
            logger.debug(
                f"锁已释放: conversation_id={conversation_id}, "
                f"lock_value={lock_info['lock_value'][:8]}..."
            )
            return True
        else:
            logger.warning(
                f"释放锁失败（已过期或被盗）: "
                f"conversation_id={conversation_id}"
            )
            del self._active_locks[conversation_id]
            return False

    async def release_all(self) -> int:
        """
        释放所有活动锁

        返回:
            释放的锁数量
        """
        conversation_ids = list(self._active_locks.keys())
        released_count = 0

        for conversation_id in conversation_ids:
            if await self.release(conversation_id):
                released_count += 1

        logger.info(f"释放了 {released_count}/{len(conversation_ids)} 个锁")
        return released_count

    def is_locked(self, conversation_id: str) -> bool:
        """
        检查会话当前是否持有锁

        参数:
            conversation_id: 要检查的会话 ID

        返回:
            如果锁处于活动状态返回 True，否则返回 False

        注意:
            ⚠️ 严重问题: 此方法是同步的，但访问被异步方法修改的共享状态
            在异步环境中调用同步方法读取共享状态是不安全的
        """
        # ⚠️ 读取 _active_locks 字典，但没有锁保护
        # 可能在另一个协程正在修改字典时读取，导致不一致或崩溃
        lock_info = self._active_locks.get(conversation_id)
        return lock_info is not None and lock_info["locked"]

    def get_active_locks(self) -> Dict[str, Dict]:
        """
        获取所有当前活动的锁

        返回:
            以 conversation_id 为键的活动锁字典

        注意:
            ⚠️ 读取 _active_locks 字典，但没有锁保护
        """
        return {
            conv_id: lock_info.copy()
            for conv_id, lock_info in self._active_locks.items()
            if lock_info["locked"]
        }

    def get_active_lock_count(self) -> int:
        """
        获取活动锁的数量

        返回:
            活动锁的数量
        """
        return sum(
            1 for lock_info in self._active_locks.values() if lock_info["locked"]
        )

    async def cleanup_expired_locks(self) -> int:
        """
        从跟踪中移除不再持有的锁

        返回:
            清理的锁数量

        注意:
            - 对每个本地记录的锁都查询 Redis 检查是否过期
            - 如果有大量锁，会产生大量 Redis 查询
        """
        expired_ids = []
        for conversation_id, lock_info in self._active_locks.items():
            lock_key = lock_info["lock_key"]
            # 检查锁在 Redis 中是否仍然存在
            exists = await self.redis.exists(lock_key)
            if not exists:
                expired_ids.append(conversation_id)

        for conversation_id in expired_ids:
            del self._active_locks[conversation_id]

        if expired_ids:
            logger.debug(f"清理了 {len(expired_ids)} 个过期锁")

        return len(expired_ids)

    async def close(self) -> None:
        """Close Redis connection and release all active locks."""
        # Release all active locks before closing
        await self.release_all()
        await self.redis.close()
        logger.debug("DistributedLock Redis connection closed")

    async def __aenter__(self):
        """Async context manager entry."""
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.close()
