"""
会话存储服务接口
处理会话历史的缓存和持久化
"""

from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any

from app.ai.schema import AgentMessage


class IConversationCache(ABC):
    """会话缓存接口"""

    @abstractmethod
    async def get_conversation(self, conversation_id: str) -> List[AgentMessage]:
        """获取会话历史"""
        pass

    @abstractmethod
    async def append_message(self, conversation_id: str, message: AgentMessage) -> None:
        """追加消息到会话"""
        pass

    @abstractmethod
    async def append_tool_call(
        self,
        conversation_id: str,
        tool_call_id: str,
        name: str,
        arguments: Dict[str, Any],
    ) -> None:
        """追加工具调用到AI消息"""
        pass

    @abstractmethod
    async def append_tool_result(
        self, conversation_id: str, tool_call_id: str, content: str
    ) -> None:
        """追加工具结果到会话"""
        pass

    @abstractmethod
    async def invalidate(self, conversation_id: str) -> None:
        """使缓存失效"""
        pass


class IConversationStorage(ABC):
    """会话存储服务接口，统一处理缓存和持久化"""

    @abstractmethod
    async def start(self) -> None:
        """启动服务"""
        pass

    @abstractmethod
    async def get_conversation(self, conversation_id: str) -> List[AgentMessage]:
        """获取会话历史"""
        pass

    @abstractmethod
    async def save_message(
        self,
        conversation_id: str,
        message_id: str,
        role: str,
        content: str,
        message_type: Optional[str] = None,
        status: str = "success",
    ) -> None:
        """保存消息到存储"""
        pass

    @abstractmethod
    async def invalidate_cache(self, conversation_id: str) -> None:
        """使缓存失效"""
        pass
