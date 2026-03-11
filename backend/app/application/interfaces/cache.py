"""
通用缓存服务接口
提供键值对缓存操作、TTL支持和列表操作
"""

from abc import ABC, abstractmethod
from typing import Any, Optional


class ICache(ABC):
    """通用缓存服务接口"""

    @abstractmethod
    async def get(self, key: str) -> Optional[str]:
        """获取键对应的值"""
        pass

    @abstractmethod
    async def set(self, key: str, value: str, ex: Optional[int] = None) -> None:
        """设置键值，支持过期时间"""
        pass

    @abstractmethod
    async def delete(self, key: str) -> None:
        """删除键"""
        pass

    @abstractmethod
    async def exists(self, key: str) -> bool:
        """检查键是否存在"""
        pass

    @abstractmethod
    async def expire(self, key: str, seconds: int) -> None:
        """设置键的过期时间"""
        pass

    @abstractmethod
    async def rpush(self, key: str, value: str) -> None:
        """将值推入列表右侧"""
        pass

    @abstractmethod
    async def llen(self, key: str) -> int:
        """获取列表长度"""
        pass

    @abstractmethod
    async def lindex(self, key: str, index: int) -> Optional[str]:
        """获取列表指定索引的值"""
        pass

    async def close(self) -> None:
        """关闭缓存资源"""
        pass
