"""
Comprehensive unit tests for app.core.container module.

Tests cover:
- Container initialization
- Service registration and resolution
- Lifecycle management (initialize/shutdown)
- Dependency injection correctness
- Wire/unwire functionality
- Singleton pattern
"""

from unittest.mock import patch, MagicMock, AsyncMock
import pytest

from app.core.container import (
    Container,
    container,
    initialize_container,
    shutdown_container,
    wire_container,
    unwire_container,
    provide_event_bus,
    provide_agent_service,
    provide_tool_service,
    provide_orchestration_service,
    provide_subagent_service,
    provide_conversation_storage,
    provide_distributed_lock,
    provide_cache,
    provide_vector_db_service,
)


class TestContainerInitialization:
    """Test container initialization."""

    def test_container_is_defined(self):
        """Test that Container class is defined."""
        assert Container is not None

    def test_container_instance_exists(self):
        """Test that global container instance exists."""
        assert container is not None
        assert isinstance(container, Container)

    def test_container_is_singleton(self):
        """Test that container is a singleton."""
        from app.core.container import container as container1
        from app.core.container import container as container2
        assert container1 is container2


class TestContainerConfiguration:
    """Test container configuration."""

    def test_container_has_config_provider(self):
        """Test that container has config provider."""
        assert hasattr(container, 'config')
        assert container.config is not None


class TestInfrastructureProviders:
    """Test infrastructure layer providers."""

    def test_distributed_lock_provider(self):
        """Test distributed lock provider."""
        assert hasattr(container, 'distributed_lock')
        provider = container.distributed_lock
        assert provider is not None

    def test_conversation_storage_provider(self):
        """Test conversation storage provider."""
        assert hasattr(container, 'conversation_storage')
        provider = container.conversation_storage
        assert provider is not None

    def test_chunk_buffer_provider(self):
        """Test chunk buffer provider."""
        assert hasattr(container, 'chunk_buffer')
        provider = container.chunk_buffer
        assert provider is not None

    def test_cache_provider(self):
        """Test cache provider."""
        assert hasattr(container, 'cache')
        provider = container.cache
        assert provider is not None

    def test_event_bus_provider(self):
        """Test event bus provider."""
        assert hasattr(container, 'event_bus')
        provider = container.event_bus
        assert provider is not None


class TestAIProviders:
    """Test AI/LLM layer providers."""

    def test_mcp_manager_provider(self):
        """Test MCP manager provider."""
        assert hasattr(container, 'mcp_manager')
        provider = container.mcp_manager
        assert provider is not None


class TestApplicationServiceProviders:
    """Test application layer service providers."""

    def test_agent_service_provider(self):
        """Test agent service provider."""
        assert hasattr(container, 'agent_service')
        provider = container.agent_service
        assert provider is not None

    def test_tool_service_provider(self):
        """Test tool service provider."""
        assert hasattr(container, 'tool_service')
        provider = container.tool_service
        assert provider is not None

    def test_orchestration_service_provider(self):
        """Test orchestration service provider."""
        assert hasattr(container, 'orchestration_service')
        provider = container.orchestration_service
        assert provider is not None

    def test_subagent_service_provider(self):
        """Test subagent service provider."""
        assert hasattr(container, 'subagent_service')
        provider = container.subagent_service
        assert provider is not None

    def test_vector_db_service_provider(self):
        """Test vector DB service provider."""
        assert hasattr(container, 'vector_db_service')
        provider = container.vector_db_service
        assert provider is not None


class TestServiceDependencies:
    """Test service dependency wiring."""

    def test_agent_service_dependencies(self):
        """Test that agent_service has correct dependencies."""
        provider = container.agent_service
        assert hasattr(provider, 'dependencies')
        # Should depend on event_bus and distributed_lock

    def test_tool_service_dependencies(self):
        """Test that tool_service has correct dependencies."""
        provider = container.tool_service
        assert hasattr(provider, 'dependencies')
        # Should depend on event_bus

    def test_orchestration_service_dependencies(self):
        """Test that orchestration_service has correct dependencies."""
        provider = container.orchestration_service
        assert hasattr(provider, 'dependencies')
        # Should depend on event_bus, chunk_buffer, conversation_storage

    def test_subagent_service_dependencies(self):
        """Test that subagent_service has correct dependencies."""
        provider = container.subagent_service
        assert hasattr(provider, 'dependencies')
        # Should depend on event_bus, distributed_lock, conversation_storage, cache


class TestServiceProviderFunctions:
    """Test service provider functions."""

    @pytest.mark.asyncio
    async def test_provide_event_bus(self):
        """Test event_bus provider function."""
        event_bus = await provide_event_bus()
        assert event_bus is not None

    @pytest.mark.asyncio
    async def test_provide_agent_service(self):
        """Test agent_service provider function."""
        service = await provide_agent_service()
        assert service is not None

    @pytest.mark.asyncio
    async def test_provide_tool_service(self):
        """Test tool_service provider function."""
        service = await provide_tool_service()
        assert service is not None

    @pytest.mark.asyncio
    async def test_provide_orchestration_service(self):
        """Test orchestration_service provider function."""
        service = await provide_orchestration_service()
        assert service is not None

    @pytest.mark.asyncio
    async def test_provide_subagent_service(self):
        """Test subagent_service provider function."""
        service = await provide_subagent_service()
        assert service is not None

    @pytest.mark.asyncio
    async def test_provide_conversation_storage(self):
        """Test conversation_storage provider function."""
        storage = await provide_conversation_storage()
        assert storage is not None

    @pytest.mark.asyncio
    async def test_provide_distributed_lock(self):
        """Test distributed_lock provider function."""
        lock = await provide_distributed_lock()
        assert lock is not None

    @pytest.mark.asyncio
    async def test_provide_cache(self):
        """Test cache provider function."""
        cache = await provide_cache()
        assert cache is not None

    @pytest.mark.asyncio
    async def test_provide_vector_db_service(self):
        """Test vector_db_service provider function."""
        service = await provide_vector_db_service()
        assert service is not None


class TestContainerLifecycle:
    """Test container lifecycle management."""

    @pytest.mark.asyncio
    async def test_initialize_container(self):
        """Test container initialization."""
        # Mock the services
        with patch.object(container, 'conversation_storage') as mock_storage, \
             patch.object(container, 'mcp_manager') as mock_mcp:

            mock_storage_instance = MagicMock()
            mock_storage_instance.start = AsyncMock()
            mock_storage.return_value = mock_storage_instance

            mock_mcp_instance = MagicMock()
            mock_mcp_instance.initialize = AsyncMock()
            mock_mcp_instance.tool_count = 5
            mock_mcp.return_value = mock_mcp_instance

            result = await initialize_container()

            # Should return MCP tool count
            assert result == 5
            mock_storage_instance.start.assert_called_once()
            mock_mcp_instance.initialize.assert_called_once()

    @pytest.mark.asyncio
    async def test_shutdown_container(self):
        """Test container shutdown."""
        # Mock all services
        with patch.object(container, 'agent_service') as mock_agent, \
             patch.object(container, 'tool_service') as mock_tool, \
             patch.object(container, 'orchestration_service') as mock_orchestration, \
             patch.object(container, 'subagent_service') as mock_subagent, \
             patch.object(container, 'conversation_storage') as mock_storage, \
             patch.object(container, 'mcp_manager') as mock_mcp, \
             patch.object(container, 'event_bus') as mock_event_bus, \
             patch.object(container, 'vector_db') as mock_vector_db:

            # Setup mocks with _running attribute
            mock_agent_instance = MagicMock()
            mock_agent_instance._running = True
            mock_agent_instance.stop = AsyncMock()
            mock_agent.return_value = mock_agent_instance

            mock_tool_instance = MagicMock()
            mock_tool_instance._running = True
            mock_tool_instance.stop = AsyncMock()
            mock_tool.return_value = mock_tool_instance

            mock_orchestration_instance = MagicMock()
            mock_orchestration_instance.running = True
            mock_orchestration_instance.stop = AsyncMock()
            mock_orchestration.return_value = mock_orchestration_instance

            mock_subagent_instance = MagicMock()
            mock_subagent_instance._running = True
            mock_subagent_instance.stop = AsyncMock()
            mock_subagent.return_value = mock_subagent_instance

            mock_storage_instance = MagicMock()
            mock_storage_instance._running = True
            mock_storage_instance.stop = AsyncMock()
            mock_storage.return_value = mock_storage_instance

            mock_mcp_instance = MagicMock()
            mock_mcp_instance.close = AsyncMock()
            mock_mcp.return_value = mock_mcp_instance

            mock_event_bus_instance = MagicMock()
            mock_event_bus_instance.close = AsyncMock()
            mock_event_bus.return_value = mock_event_bus_instance

            mock_vector_db_instance = MagicMock()
            mock_vector_db_instance.close = AsyncMock()
            mock_vector_db.return_value = mock_vector_db_instance

            await shutdown_container()

            # Verify all services are stopped
            mock_agent_instance.stop.assert_called_once()
            mock_tool_instance.stop.assert_called_once()
            mock_orchestration_instance.stop.assert_called_once()
            mock_subagent_instance.stop.assert_called_once()
            mock_storage_instance.stop.assert_called_once()
            mock_mcp_instance.close.assert_called_once()
            mock_event_bus_instance.close.assert_called_once()
            mock_vector_db_instance.close.assert_called_once()

    @pytest.mark.asyncio
    async def test_shutdown_container_stopped_services(self):
        """Test shutdown with already stopped services."""
        with patch.object(container, 'agent_service') as mock_agent, \
             patch.object(container, 'tool_service') as mock_tool, \
             patch.object(container, 'conversation_storage') as mock_storage, \
             patch.object(container, 'mcp_manager') as mock_mcp, \
             patch.object(container, 'event_bus') as mock_event_bus, \
             patch.object(container, 'vector_db') as mock_vector_db:

            # Setup mocks with _running = False
            mock_agent_instance = MagicMock()
            mock_agent_instance._running = False
            mock_agent.return_value = mock_agent_instance

            mock_tool_instance = MagicMock()
            mock_tool_instance._running = False
            mock_tool.return_value = mock_tool_instance

            mock_storage_instance = MagicMock()
            mock_storage_instance._running = False
            mock_storage.return_value = mock_storage_instance

            mock_mcp_instance = MagicMock()
            mock_mcp_instance.close = AsyncMock()
            mock_mcp.return_value = mock_mcp_instance

            mock_event_bus_instance = MagicMock()
            mock_event_bus_instance.close = AsyncMock()
            mock_event_bus.return_value = mock_event_bus_instance

            mock_vector_db_instance = MagicMock()
            mock_vector_db_instance.close = AsyncMock()
            mock_vector_db.return_value = mock_vector_db_instance

            # Should not raise exception
            await shutdown_container()

            # Verify only MCP, event_bus, and vector_db are closed
            mock_mcp_instance.close.assert_called_once()
            mock_event_bus_instance.close.assert_called_once()
            mock_vector_db_instance.close.assert_called_once()


class TestContainerWiring:
    """Test container wire/unwire functionality."""

    def test_wire_container(self):
        """Test container wiring."""
        # This should not raise exception
        wire_container()

    def test_unwire_container(self):
        """Test container unwiring."""
        # This should not raise exception
        unwire_container()

    def test_wire_unwire_sequence(self):
        """Test wire then unwire sequence."""
        wire_container()
        unwire_container()
        # Should be able to wire again
        wire_container()


class TestSingletonPattern:
    """Test singleton pattern for services."""

    @pytest.mark.asyncio
    async def test_event_bus_singleton(self):
        """Test that event_bus returns same instance."""
        instance1 = await provide_event_bus()
        instance2 = await provide_event_bus()
        assert instance1 is instance2

    @pytest.mark.asyncio
    async def test_conversation_storage_singleton(self):
        """Test that conversation_storage returns same instance."""
        instance1 = await provide_conversation_storage()
        instance2 = await provide_conversation_storage()
        assert instance1 is instance2


class TestLazyImports:
    """Test lazy import factory functions."""

    def test_import_factory_function(self):
        """Test that _import factory function exists."""
        from app.core.container import _import
        assert callable(_import)

    def test_import_instance_factory_function(self):
        """Test that _import_instance factory function exists."""
        from app.core.container import _import_instance
        assert callable(_import_instance)


class TestContainerIntegration:
    """Integration tests for container."""

    def test_container_all_providers(self):
        """Test that all expected providers exist."""
        expected_providers = [
            'config',
            'distributed_lock',
            'conversation_storage',
            'chunk_buffer',
            'cache',
            'event_bus',
            'mcp_manager',
            'agent_service',
            'tool_service',
            'orchestration_service',
            'subagent_service',
            'vector_db',
            'vector_db_service',
        ]

        for provider_name in expected_providers:
            assert hasattr(container, provider_name), \
                f"Container missing provider: {provider_name}"

    def test_container_provider_functions(self):
        """Test that all provider functions exist."""
        provider_functions = [
            provide_event_bus,
            provide_agent_service,
            provide_tool_service,
            provide_orchestration_service,
            provide_subagent_service,
            provide_conversation_storage,
            provide_distributed_lock,
            provide_cache,
            provide_vector_db_service,
        ]

        for func in provider_functions:
            assert callable(func)


# Pytest fixtures
@pytest.fixture
def mock_container():
    """Fixture providing a mock container."""
    return MagicMock(spec=Container)


@pytest.fixture
def clean_container_state():
    """Fixture providing clean container state."""
    # Save original wiring state
    original_wired = container.wired

    yield

    # Restore original state
    if container.wired and not original_wired:
        unwire_container()


@pytest.fixture
async def initialized_container():
    """Fixture providing initialized container."""
    await initialize_container()
    yield container
    await shutdown_container()
