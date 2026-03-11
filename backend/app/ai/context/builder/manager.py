from typing import Any

from app.ai.context.builder.base import ContextBuilder
from app.ai.context.builder.registry import context_builder_registry
from app.ai.repository.context_builder import context_builder_repository

class ContextBuilderManager:
    @staticmethod
    async def get_context_builder(builder_name: str) -> ContextBuilder | None:
        parts = builder_name.split(':')
        if len(parts) == 1:
            return context_builder_registry.get(builder_name)
        elif len(parts) == 2:
            user_email, builder_name = parts
            config_dict = await context_builder_repository.get_context_builder(user_email, builder_name)
            if config_dict:
                return _ContextBuilder(config_dict)
        else:
            return None

class _ContextBuilder(ContextBuilder):
    def __init__(self, config_dict: dict[str, Any]):
        self._name = config_dict['name']
        self._description = config_dict['description']
        self._provider_names = config_dict['provider_names']
        self._provider_configs = config_dict.get('provider_configs', {})
        super().__init__(self._provider_names, self._provider_configs)

    @property
    def name(self) -> str:
        return self._name

    @property
    def description(self) -> str:
        return self._description