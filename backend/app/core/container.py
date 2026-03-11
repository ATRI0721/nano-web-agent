"""
Dependency Injection Container using dependency-injector.

This container manages all application services and their dependencies.
Provides:
- Service lifecycle management
- Configuration injection
- Resource cleanup on shutdown
"""

from typing import TYPE_CHECKING

from dependency_injector import containers, providers
from dependency_injector.wiring import Provide

from app.core.logger import logger


# Lazy import factory to avoid circular imports
def _import(module_path: str, attr: str):
    """Import a module attribute at runtime to avoid circular imports."""
    def factory():
        module = __import__(module_path, fromlist=[attr])
        return getattr(module, attr)
    return factory


# Import a class and return an instance factory
def _import_instance(module_path: str, attr: str):
    """Import a class and return a factory that creates instances."""
    def factory(**kwargs):
        module = __import__(module_path, fromlist=[attr])
        cls = getattr(module, attr)
        return cls(**kwargs)  # Create instance with dependencies
    return factory


class Container(containers.DeclarativeContainer):
    """
    Main dependency injection container.

    Wire diagram:
        EventBus
           ├── AgentService (DistributedLock)
           ├── ToolService
           ├── OrchestrationService (ConversationStorage, ChunkBuffer)
           └── SubagentService (DistributedLock, ConversationStorage, Cache)
    """

    # ========================================================================
    # Configuration
    # ========================================================================

    config = providers.Configuration()

    # ========================================================================
    # Infrastructure Layer - Cache & Storage
    # ========================================================================

    # Distributed lock for concurrent operations
    distributed_lock = providers.Singleton(
        _import_instance("app.infrastructure", "DistributedLock")
    )

    # Conversation storage for persistence
    conversation_storage = providers.Singleton(
        _import_instance("app.infrastructure", "ConversationStorage")
    )

    # AI chunk buffer for streaming responses
    chunk_buffer = providers.Singleton(
        _import_instance("app.infrastructure", "MemoryAIChunkBuffer")
    )

    # In-memory cache
    cache = providers.Singleton(
        _import_instance("app.infrastructure", "MemoryCache")
    )

    # ========================================================================
    # Infrastructure Layer - Event Bus
    # ========================================================================

    # Event bus implementation (currently MemoryEventBus)
    # Can be easily swapped with RedisEventBus, KafkaEventBus, etc.
    event_bus = providers.Singleton(
        _import_instance("app.infrastructure", "MemoryEventBus")
    )

    # ========================================================================
    # AI/LLM Layer - MCP Integration
    # ========================================================================

    # MCP client manager - manages connections to MCP servers
    mcp_manager = providers.Singleton(
        _import_instance("app.ai.tools.mcp.manager", "MCPClientManager")
    )

    # ========================================================================
    # Application Layer - Services
    # ========================================================================

    # Agent service - manages AI agents
    agent_service = providers.Singleton(
        _import_instance("app.application.services.agent", "AgentService"),
        event_bus=event_bus,
        distributed_lock=distributed_lock,
    )

    # Tool service - manages available tools
    tool_service = providers.Singleton(
        _import_instance("app.application.services.tool", "ToolService"),
        event_bus=event_bus,
    )

    # Orchestration service - coordinates message processing
    orchestration_service = providers.Singleton(
        _import_instance("app.application.services.orchestration", "MessageOrchestrationService"),
        event_bus=event_bus,
        chunk_buffer=chunk_buffer,
        conversation_storage=conversation_storage,
    )

    # Subagent service - manages sub-agent coordination
    subagent_service = providers.Singleton(
        _import_instance("app.application.services.subagent", "SubagentService"),
        event_bus=event_bus,
        distributed_lock=distributed_lock,
        conversation_storage=conversation_storage,
        cache=cache,
    )

    # Vector database - ChromaDB implementation with configuration
    vector_db = providers.Singleton(
        _import_instance("app.infrastructure", "ChromaVectorDB"),
        persist_dir=str(_import("app.core.config", "config")().VECTOR_DB_DIR),
        ollama_model=_import("app.core.config", "config")().OLLAMA_EMBEDDING_MODEL,
        ollama_base_url=_import("app.core.config", "config")().OLLAMA_BASE_URL,
    )

    # Vector DB service - manages vector operations
    vector_db_service = providers.Singleton(
        _import_instance("app.application.services.vector_db", "VectorDBService"),
        db=vector_db,
    )

    # Local file storage - file storage backend
    local_file_storage = providers.Singleton(
        _import_instance("app.infrastructure", "LocalFileStorage")
    )

    # File service - manages file operations
    file_service = providers.Singleton(
        _import_instance("app.application.services.file", "FileService"),
        storage=local_file_storage,
    )


# ============================================================================
# Global container instance
# ============================================================================

# Create global container instance
container = Container()


# ============================================================================
# Convenience dependency providers for FastAPI
# ============================================================================

# These can be used with FastAPI's Depends()
# Example: EventBusDep = Annotated[IEventBus, Depends(provide_event_bus)]
# Or use with dependency-injector's wiring:
# from app.core.container import container
# from dependency_injector.wiring import inject, Provide

async def provide_event_bus():
    """Provide event_bus instance."""
    return container.event_bus()


async def provide_agent_service():
    """Provide agent_service instance."""
    return container.agent_service()


async def provide_tool_service():
    """Provide tool_service instance."""
    return container.tool_service()


async def provide_orchestration_service():
    """Provide orchestration_service instance."""
    return container.orchestration_service()


async def provide_subagent_service():
    """Provide subagent_service instance."""
    return container.subagent_service()


async def provide_conversation_storage():
    """Provide conversation_storage instance."""
    return container.conversation_storage()


async def provide_distributed_lock():
    """Provide distributed_lock instance."""
    return container.distributed_lock()


async def provide_cache():
    """Provide cache instance."""
    return container.cache()


async def provide_vector_db_service():
    """Provide vector_db_service instance."""
    return container.vector_db_service()


async def provide_file_service():
    """Provide file_service instance."""
    return container.file_service()


# ============================================================================
# Lifecycle management
# ============================================================================

async def initialize_container() -> int:
    """
    Initialize all async resources in the container.

    Call this during application startup to initialize:
    - Conversation storage
    - MCP manager (connects to MCP servers)
    - Event bus
    - Other async resources

    Returns:
        The number of MCP tools registered (0 if none)
    """
    # Initialize conversation storage
    conversation_storage = container.conversation_storage()
    await conversation_storage.start()

    # Initialize MCP manager
    mcp_manager = container.mcp_manager()
    await mcp_manager.initialize()

    return mcp_manager.tool_count


async def shutdown_container() -> None:
    """
    Shutdown all resources in the container.

    Call this during application shutdown to:
    - Stop all services
    - Close MCP connections
    - Close event bus
    - Close Redis connections
    - Close database connections
    - Clean up resources
    """
    # Shutdown services
    agent_service = container.agent_service()
    tool_service = container.tool_service()
    orchestration_service = container.orchestration_service()
    subagent_service = container.subagent_service()

    if hasattr(agent_service, '_running') and agent_service._running:
        await agent_service.stop()
    if hasattr(tool_service, '_running') and tool_service._running:
        await tool_service.stop()
    if hasattr(orchestration_service, 'running') and orchestration_service.running:
        await orchestration_service.stop()
    if hasattr(subagent_service, '_running') and subagent_service._running:
        await subagent_service.stop()

    # Shutdown conversation storage
    conversation_storage = container.conversation_storage()
    if hasattr(conversation_storage, '_running') and conversation_storage._running:
        await conversation_storage.stop()

    # Close MCP connections
    mcp_manager = container.mcp_manager()
    await mcp_manager.close()

    # Close event bus
    event_bus = container.event_bus()
    await event_bus.close()

    # Close vector DB connection
    vector_db = container.vector_db()
    await vector_db.close()

    # Close distributed lock (Redis connection)
    distributed_lock = container.distributed_lock()
    if hasattr(distributed_lock, 'close'):
        await distributed_lock.close()

    # Close conversation cache (Redis connection)
    from app.infrastructure.conversation.conversation import conversation_cache
    if hasattr(conversation_cache, 'close'):
        await conversation_cache.close()

    # Close cache
    cache = container.cache()
    if hasattr(cache, 'close'):
        await cache.close()

    # Close chunk buffer
    chunk_buffer = container.chunk_buffer()
    if hasattr(chunk_buffer, 'close'):
        await chunk_buffer.close()

    # Close database connections
    from app.database.db import close_db
    await close_db()

    # Unbind container
    container.unwire()

    logger.info("All container resources cleaned up")


def wire_container() -> None:
    """
    Wire the container for automatic dependency injection.

    This enables the use of @inject decorator and Provide[] for dependencies.
    """
    container.wire(modules=[
        "app.apis.chat",
        "app.core.deps",
    ])


def unwire_container() -> None:
    """Unwire the container."""
    container.unwire()
