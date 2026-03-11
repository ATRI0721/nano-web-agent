"""AI 仓库接口定义，定义各类存储的抽象接口"""

from abc import ABC, abstractmethod
from typing import Any, Literal

from app.ai.schema import AgentMessage


class HistoryRepository(ABC):
    """对话历史存储接口

    定义对话历史存储的抽象方法，用于从数据库或缓存中获取对话历史。
    """

    @abstractmethod
    async def get_history(self, conversation_id: str) -> list[AgentMessage]:
        """获取指定对话的历史消息

        Args:
            conversation_id: 对话ID

        Returns:
            消息列表
        """
        pass


class MemoryRepository(ABC):
    """记忆系统存储接口

    定义用户记忆存储的抽象方法，支持长期记忆和短期记忆的读写操作。
    """

    @abstractmethod
    async def get_memory(self, user_email: str, type: Literal["long_term", "short_term"]) -> str:
        """获取用户指定类型的记忆内容

        Args:
            user_email: 用户邮箱
            type: 记忆类型，"long_term" 或 "short_term"

        Returns:
            记忆内容字符串
        """
        pass

    @abstractmethod
    async def append_memory(self, user_email: str, content: str, type: Literal["long_term", "short_term"]) -> None:
        """追加内容到用户记忆

        Args:
            user_email: 用户邮箱
            content: 要追加的内容
            type: 记忆类型，"long_term" 或 "short_term"
        """
        pass

    @abstractmethod
    async def update_memory(self, user_email: str, content: str, type: Literal["long_term", "short_term"]) -> None:
        """更新用户记忆内容

        Args:
            user_email: 用户邮箱
            content: 新的记忆内容
            type: 记忆类型，"long_term" 或 "short_term"
        """
        pass


class KnowledgeBase(ABC):
    """RAG 知识库接口

    定义检索增强生成（RAG）知识库的抽象方法。
    """

    @abstractmethod
    async def retrieve(self, query: str) -> list[Any]:
        """根据查询从知识库检索相关内容

        Args:
            query: 查询字符串

        Returns:
            检索结果列表
        """
        pass


class AgentRepository(ABC):
    """Agent 配置存储接口

    定义 Agent 配置的增删改查操作。
    """

    @abstractmethod
    async def save_agent(self, user_email: str, name: str, config: dict) -> None:
        """保存新的 agent 配置

        Args:
            user_email: 用户邮箱
            name: agent 名称
            config: agent 配置字典
        """
        pass

    @abstractmethod
    async def get_agent(self, user_email: str, name: str) -> dict | None:
        """获取指定 agent 的配置

        Args:
            user_email: 用户邮箱
            name: agent 名称

        Returns:
            agent 配置字典，如果不存在则返回 None
        """
        pass

    @abstractmethod
    async def list_agents(self, user_email: str) -> list[dict]:
        """列出用户的所有 agent 配置

        Args:
            user_email: 用户邮箱

        Returns:
            agent 配置字典列表
        """
        pass

    @abstractmethod
    async def delete_agent(self, user_email: str, name: str) -> bool:
        """删除指定的 agent 配置

        Args:
            user_email: 用户邮箱
            name: agent 名称

        Returns:
            是否删除成功
        """
        pass

    @abstractmethod
    async def update_agent(self, user_email: str, name: str, config: dict) -> bool:
        """更新 agent 配置

        Args:
            user_email: 用户邮箱
            name: agent 名称
            config: 新的 agent 配置字典

        Returns:
            是否更新成功
        """
        pass


class ContextBuilderRepository(ABC):
    """Context Builder 配置存储接口

    定义 Context Builder 配置的增删改查操作。
    """

    @abstractmethod
    async def save_context_builder(self, user_email: str, name: str, config: dict) -> None:
        """保存新的 context builder 配置

        Args:
            user_email: 用户邮箱
            name: context builder 名称
            config: context builder 配置字典
        """
        pass

    @abstractmethod
    async def get_context_builder(self, user_email: str, name: str) -> dict | None:
        """获取指定 context builder 的配置

        Args:
            user_email: 用户邮箱
            name: context builder 名称

        Returns:
            context builder 配置字典，如果不存在则返回 None
        """
        pass

    @abstractmethod
    async def list_context_builders(self, user_email: str) -> list[dict]:
        """列出用户的所有 context builder 配置

        Args:
            user_email: 用户邮箱

        Returns:
            context builder 配置字典列表
        """
        pass

    @abstractmethod
    async def delete_context_builder(self, user_email: str, name: str) -> bool:
        """删除指定的 context builder 配置

        Args:
            user_email: 用户邮箱
            name: context builder 名称

        Returns:
            是否删除成功
        """
        pass

    @abstractmethod
    async def update_context_builder(self, user_email: str, name: str, config: dict) -> bool:
        """更新 context builder 配置

        Args:
            user_email: 用户邮箱
            name: context builder 名称
            config: 新的 context builder 配置字典

        Returns:
            是否更新成功
        """
        pass
