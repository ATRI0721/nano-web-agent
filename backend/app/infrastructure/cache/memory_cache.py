"""
In-memory implementation of cache service.
Provides simple key-value and list operations using process-local storage.

Note: This implementation uses process-local storage.
Data will be lost if the process restarts.
Not suitable for multi-process deployments.
"""

import asyncio
import time
from typing import Dict, List, Optional
from app.core.logger import logger
from app.application.interfaces import ICache


class _CacheItem:
    """缓存项，包含值和过期时间"""

    def __init__(self, value: str, ex: Optional[float] = None):
        self.value = value
        self.expiry = ex if ex is not None else float('inf')

    def is_expired(self) -> bool:
        """检查是否已过期"""
        return time.time() > self.expiry


class MemoryCache(ICache):
    """
    内存缓存服务实现

    职责:
    - 提供简单的键值对缓存操作
    - 支持过期时间 (TTL)
    - 支持列表操作
    - 自动清理过期条目

    注意: 此实现是进程本地的。进程重启时数据会丢失。
    如需分布式系统，请使用 Redis 实现。
    """

    def __init__(self, auto_cleanup: bool = True, cleanup_interval: float = 60.0):
        """
        初始化内存缓存。

        Args:
            auto_cleanup: 是否自动清理过期条目
            cleanup_interval: 清理间隔（秒）
        """
        self._store: Dict[str, _CacheItem] = {}
        self._lists: Dict[str, List[str]] = {}
        self._list_expiry: Dict[str, float] = {}
        self._lock = asyncio.Lock()
        self._auto_cleanup = auto_cleanup
        self._cleanup_interval = cleanup_interval
        self._cleanup_task: Optional[asyncio.Task] = None

        if self._auto_cleanup:
            self._cleanup_task = asyncio.create_task(self._cleanup_expired())

    async def get(self, key: str) -> Optional[str]:
        """获取键值"""
        async with self._lock:
            item = self._store.get(key)
            if item is None:
                return None
            if item.is_expired():
                del self._store[key]
                return None
            return item.value

    async def set(self, key: str, value: str, ex: Optional[int] = None) -> None:
        """设置键值"""
        async with self._lock:
            expiry = time.time() + ex if ex is not None else None
            self._store[key] = _CacheItem(value, expiry)

    async def delete(self, key: str) -> None:
        """删除键"""
        async with self._lock:
            self._store.pop(key, None)
            self._lists.pop(key, None)
            self._list_expiry.pop(key, None)

    async def exists(self, key: str) -> bool:
        """检查键是否存在"""
        async with self._lock:
            item = self._store.get(key)
            if item is None:
                # 检查是否是列表
                if key in self._lists:
                    expiry = self._list_expiry.get(key)
                    if expiry is None or time.time() <= expiry:
                        return True
                    else:
                        # 列表已过期
                        del self._lists[key]
                        del self._list_expiry[key]
                return False
            if item.is_expired():
                del self._store[key]
                return False
            return True

    async def expire(self, key: str, seconds: int) -> None:
        """设置键的过期时间"""
        async with self._lock:
            # 检查是否是普通键
            if key in self._store:
                item = self._store[key]
                item.expiry = time.time() + seconds
            # 检查是否是列表
            elif key in self._lists:
                self._list_expiry[key] = time.time() + seconds

    async def rpush(self, key: str, value: str) -> None:
        """将值推入列表右侧"""
        async with self._lock:
            if key not in self._lists:
                self._lists[key] = []
            self._lists[key].append(value)
            logger.debug(f"RPUSH: key={key}, value_length={len(value)}, list_size={len(self._lists[key])}")

    async def llen(self, key: str) -> int:
        """获取列表长度"""
        async with self._lock:
            # 检查列表是否过期
            if key in self._list_expiry:
                if time.time() > self._list_expiry[key]:
                    del self._lists[key]
                    del self._list_expiry[key]
                    return 0
            return len(self._lists.get(key, []))

    async def lindex(self, key: str, index: int) -> Optional[str]:
        """获取列表中指定索引的值"""
        async with self._lock:
            # 检查列表是否过期
            if key in self._list_expiry:
                if time.time() > self._list_expiry[key]:
                    del self._lists[key]
                    del self._list_expiry[key]
                    return None
            lst = self._lists.get(key)
            if lst is None or index < 0 or index >= len(lst):
                return None
            return lst[index]

    async def _cleanup_expired(self) -> None:
        """后台任务，定期清理过期条目"""
        while True:
            try:
                await asyncio.sleep(self._cleanup_interval)
                current_time = time.time()
                removed_count = 0

                async with self._lock:
                    # 清理过期的键值对
                    expired_keys = [
                        k for k, v in self._store.items()
                        if v.is_expired()
                    ]
                    for k in expired_keys:
                        del self._store[k]
                        removed_count += 1

                    # 清理过期的列表
                    expired_lists = [
                        k for k, expiry in self._list_expiry.items()
                        if expiry < current_time
                    ]
                    for k in expired_lists:
                        del self._lists[k]
                        del self._list_expiry[k]
                        removed_count += 1

                if removed_count > 0:
                    logger.debug(f"Cleaned up {removed_count} expired cache entries")

            except asyncio.CancelledError:
                logger.info("Memory cache cleanup task cancelled")
                break
            except Exception as e:
                logger.error(f"Error in memory cache cleanup: {e}")

    async def close(self) -> None:
        """停止清理任务并清空所有缓存"""
        if self._cleanup_task:
            self._cleanup_task.cancel()
            try:
                await self._cleanup_task
            except asyncio.CancelledError:
                pass

        async with self._lock:
            self._store.clear()
            self._lists.clear()
            self._list_expiry.clear()

        logger.info("Memory cache closed and cleared")
