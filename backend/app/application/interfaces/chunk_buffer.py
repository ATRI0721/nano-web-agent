"""
AI输出分块缓冲区接口
管理流式AI输出的分块缓冲和检索
"""

from abc import ABC, abstractmethod
from typing import Optional


class IAIChunkBuffer(ABC):
    """AI输出分块缓冲区接口"""

    @abstractmethod
    async def append_ai_chunk(self, ai_msg_id: str, content: str) -> None:
        """追加文本分块到缓冲区"""
        pass

    @abstractmethod
    async def get_and_clear_ai_chunks(self, ai_msg_id: str) -> str:
        """获取并清除所有累积分块"""
        pass

    @abstractmethod
    async def has_chunks(self, ai_msg_id: str) -> bool:
        """检查是否有缓冲分块"""
        pass

    @abstractmethod
    async def get_chunks_without_clear(self, ai_msg_id: str) -> str:
        """获取分块而不清除缓冲区"""
        pass

    async def close(self) -> None:
        """关闭缓冲区资源"""
        pass
