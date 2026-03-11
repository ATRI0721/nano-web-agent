from app.ai.context.builder.base import ContextBuilder
from app.ai.context.builder.default import DefaultContextBuilder
from app.ai.context.builder.subagent import SubAgentContextBuilder


class ContextBuilderRegistry:
    def __init__(self, builders: list[ContextBuilder] | None = None):
        builders = builders or []
        self._builders = {builder.name: builder for builder in builders}

    def register(self, builder: ContextBuilder):
        self._builders[builder.name] = builder

    def get(self, name: str) -> ContextBuilder | None:
        return self._builders.get(name)

    def has(self, name: str) -> bool:
        return name in self._builders

    @property
    def names(self) -> list[str]:
        return list(self._builders.keys())

    @property
    def infos(self) -> list[dict[str, str]]:
        return [builder.info for builder in self._builders.values()]

context_builder_registry = ContextBuilderRegistry()
context_builder_registry.register(DefaultContextBuilder())
context_builder_registry.register(SubAgentContextBuilder())