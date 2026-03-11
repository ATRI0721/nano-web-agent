"""
分布式锁服务接口
为会话提供分布式锁保证串行化处理
"""

from abc import ABC, abstractmethod
from typing import Optional, Dict


class IDistributedLock(ABC):
    """分布式锁管理器接口"""

    @abstractmethod
    async def acquire(
        self,
        conversation_id: str,
        timeout: Optional[float] = None,
        ttl: Optional[int] = None,
    ) -> bool:
        """获取分布式锁"""
        pass

    @abstractmethod
    async def release(self, conversation_id: str) -> bool:
        """释放分布式锁"""
        pass

    @abstractmethod
    async def release_all(self) -> int:
        """释放所有活动锁"""
        pass

    @abstractmethod
    def is_locked(self, conversation_id: str) -> bool:
        """检查会话是否持有锁"""
        pass

    @abstractmethod
    def get_active_locks(self) -> Dict[str, Dict]:
        """获取所有活动锁"""
        pass

    @abstractmethod
    def get_active_lock_count(self) -> int:
        """获取活动锁数量"""
        pass
