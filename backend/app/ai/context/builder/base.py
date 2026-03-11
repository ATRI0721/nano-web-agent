from abc import ABC, abstractmethod
from typing import Any

from app.ai.context.base import Context
from app.ai.context.provider.base import ContextProvider
from app.application.schema.message import AgentTaskMessage
from app.ai.context.provider.registry import context_provider_registry


class ContextBuilder(ABC):
    """上下文构建器抽象基类"""

    @property
    @abstractmethod
    def name(self) -> str:
        """构建器名称"""
        ...

    @property
    @abstractmethod
    def description(self) -> str:
        """构建器描述"""
        ...

    def __init__(self, provider_names: list[str], provider_configs: dict[str, Any] | None = None):
        """初始化上下文构建器

        Args:
            provider_names: 提供者名称列表
            provider_configs: 提供者配置字典
        """
        providers = []
        for provider_name in provider_names:
            provider = context_provider_registry.get(provider_name)
            if provider is None:
                raise ValueError(f"Context provider {provider_name} not found")
            providers.append(provider)
        self._providers: list[ContextProvider] = providers
        self._provider_configs: dict[str, Any] = provider_configs or {}

    def get_provider_params(self, provider_name: str, conversation_meta: dict[str, Any]) -> dict[str, Any]:
        """获取提供者参数

        Args:
            provider_name: 提供者名称
            conversation_meta: 会话级别的元数据字典（不用于参数覆盖）

        Returns:
            提供者的默认参数
        """
        return self._provider_configs.get(provider_name, {})

    async def build(self, request: AgentTaskMessage) -> Context:
        """构建上下文

        为每个提供者注入特定参数，provider 参数优先级更高

        Args:
            request: Agent 任务消息

        Returns:
            构建好的上下文
        """
        context = Context()
        for provider in self._providers:
            provider_params = self.get_provider_params(provider.name, request.meta)
            # 修复 meta 参数合并逻辑：provider 参数优先级更高
            enriched_meta = {**provider_params, **request.meta}
            enriched_request = request.model_copy(update={"meta": enriched_meta})
            context = await provider.provide(context, enriched_request)
        return context
    @property
    def provider_names(self) -> list[str]:
        """获取提供者名称列表"""
        return [provider.name for provider in self._providers]

    @property
    def info(self) -> dict[str, Any]:
        """获取构建器信息"""
        return {
            "name": self.name,
            "description": self.description,
            "provider_names": self.provider_names,
            "provider_configs": self._provider_configs
        }

    def validate_meta(self, meta: dict[str, Any]) -> list[str]:
        """验证构建器默认参数

        根据提供者架构验证构建器默认参数

        Args:
            meta: 元数据字典（在验证中不使用）

        Returns:
            错误消息列表（如果有效则为空）
        """
        errors = []
        for provider in self._providers:
            # 根据提供者架构验证构建器默认值
            builder_params = self._provider_configs.get(provider.name, {})
            provider_errors = provider.validate_params(builder_params)
            for err in provider_errors:
                errors.append(f"[{provider.name}] {err}")
        return errors