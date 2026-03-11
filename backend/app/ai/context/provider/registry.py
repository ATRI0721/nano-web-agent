from app.ai.context.provider.base import ContextProvider
from app.ai.context.provider.history import HistoryProvider
from app.ai.context.provider.sliding_window import SlidingWindow
from app.ai.context.provider.subagent_result import SubagentResultProvider
from app.ai.context.provider.rag import RAGProvider
from app.ai.context.provider.memory import MemoryProvider
from app.ai.context.provider.attachment import AttachmentProvider


class ContextProviderRegistry:
    def __init__(self, providers: list[ContextProvider] = []):
        self.providers = {provider.name: provider for provider in providers}

    def register(self, provider: ContextProvider):
        self.providers[provider.name] = provider

    def get(self, name: str) -> ContextProvider | None:
        return self.providers.get(name)

    def has(self, name: str) -> bool:
        return name in self.providers

    @property
    def names(self) -> list[str]:
        return list(self.providers.keys())

    @property
    def infos(self) -> list[dict]:
        return [provider.info for provider in self.providers.values()]

context_provider_registry = ContextProviderRegistry()
context_provider_registry.register(HistoryProvider())
context_provider_registry.register(SlidingWindow())
context_provider_registry.register(SubagentResultProvider())
context_provider_registry.register(RAGProvider())
context_provider_registry.register(MemoryProvider())
context_provider_registry.register(AttachmentProvider())