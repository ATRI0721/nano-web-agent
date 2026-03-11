"""
Unit tests for MCPClient async context manager protocol.

This test suite verifies that the MCPClient properly implements
the async context manager protocol with automatic resource management.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.ai.tools.mcp.clients.base import MCPClient, MCPToolInfo


class MockMCPClient(MCPClient):
    """Mock MCP client for testing."""

    async def _connect_transport(self) -> None:
        """Mock transport connection."""
        self._session = MagicMock()
        self._session.initialize = AsyncMock()
        self._session.list_tools = AsyncMock(return_value=MagicMock(tools=[]))
        self._session.call_tool = AsyncMock(return_value="mock_result")


class TestMCPClientContextManager:
    """Test suite for MCPClient async context manager functionality."""

    @pytest.mark.asyncio
    async def test_async_context_manager_enter_exit(self):
        """Test that __aenter__ connects and __aexit__ closes."""
        client = MockMCPClient("test_server", {})

        # Verify not connected initially
        assert not client.is_connected

        async with client:
            # Should be connected inside context
            assert client.is_connected
            assert client._session is not None

        # Should be closed after context
        assert not client.is_connected
        assert client._session is None

    @pytest.mark.asyncio
    async def test_async_context_manager_returns_self(self):
        """Test that __aenter__ returns self."""
        client = MockMCPClient("test_server", {})

        async with client as context_client:
            assert context_client is client
            assert isinstance(context_client, MCPClient)

    @pytest.mark.asyncio
    async def test_async_context_manager_exception_handling(self):
        """Test that exceptions are handled properly in context manager."""
        client = MockMCPClient("test_server", {})

        with pytest.raises(ValueError, match="Test exception"):
            async with client:
                assert client.is_connected
                raise ValueError("Test exception")

        # Connection should still be closed even after exception
        assert not client.is_connected

    @pytest.mark.asyncio
    async def test_async_context_manager_connection_failure(self):
        """Test that connection failures are properly propagated."""
        client = MockMCPClient("test_server", {})

        # Make connect fail
        async def failing_connect():
            raise ConnectionError("Connection failed")

        client.connect = failing_connect

        with pytest.raises(ConnectionError, match="Connection failed"):
            async with client:
                pass

        # Should not be connected
        assert not client.is_connected

    @pytest.mark.asyncio
    async def test_manual_connect_close_still_works(self):
        """Test that manual connect/close still works as expected."""
        client = MockMCPClient("test_server", {})

        assert not client.is_connected

        await client.connect()
        assert client.is_connected

        await client.close()
        assert not client.is_connected

    @pytest.mark.asyncio
    async def test_close_is_idempotent(self):
        """Test that calling close() multiple times is safe."""
        client = MockMCPClient("test_server", {})

        await client.connect()
        assert client.is_connected

        # First close
        await client.close()
        assert not client.is_connected

        # Second close should not raise
        await client.close()
        assert not client.is_connected

    @pytest.mark.asyncio
    async def test_context_manager_with_operations(self):
        """Test context manager with actual MCP operations."""
        # Create a custom mock client with proper async session setup
        class CustomMockClient(MCPClient):
            def __init__(self, server_name: str, server_config: dict):
                super().__init__(server_name, server_config)
                self.mock_tools = []
                self.mock_results = {}

            async def _connect_transport(self) -> None:
                """Create a proper async mock session."""
                self._session = MagicMock()
                self._session.initialize = AsyncMock()
                self._session.list_tools = AsyncMock(return_value=MagicMock(tools=self.mock_tools))
                self._session.call_tool = AsyncMock(return_value={"result": "success"})

            def set_mock_tools(self, tools):
                """Set mock tools for testing."""
                self.mock_tools = tools

        client = CustomMockClient("test_server", {})

        # Setup mock tools
        mock_tool = MagicMock()
        mock_tool.name = "test_tool"
        mock_tool.description = "Test tool"
        mock_tool.inputSchema = {"type": "object"}

        client.set_mock_tools([mock_tool])

        async with client as ctx_client:
            # List tools
            tools = await ctx_client.list_tools()
            assert len(tools) == 1
            assert tools[0].name == "test_tool"

            # Call tool
            result = await ctx_client.call_tool("test_tool", {"arg": "value"})
            assert result is not None

    @pytest.mark.asyncio
    async def test_context_manager_nested_usage(self):
        """Test that context manager can be used in nested scenarios."""
        client1 = MockMCPClient("server1", {})
        client2 = MockMCPClient("server2", {})

        async with client1:
            assert client1.is_connected
            assert not client2.is_connected

            async with client2:
                assert client1.is_connected
                assert client2.is_connected

            assert client1.is_connected
            assert not client2.is_connected

        assert not client1.is_connected
        assert not client2.is_connected

    @pytest.mark.asyncio
    async def test_from_server_config_factory_with_context_manager(self):
        """Test that factory method works with context manager."""
        mock_config = MagicMock()
        mock_config.name = "test_server"
        mock_config.to_client_config = MagicMock(return_value={})

        # Import the actual create_mcp_client to patch it correctly
        from app.ai.tools.mcp.clients import create_mcp_client

        with patch('app.ai.tools.mcp.clients.create_mcp_client') as mock_create:
            mock_create.return_value = MockMCPClient("test_server", {})

            async with MCPClient.from_server_config(mock_config) as client:
                assert client.is_connected
                assert client.server_name == "test_server"

            # Should be closed after context
            assert not client.is_connected

    @pytest.mark.asyncio
    async def test_close_with_session_cleanup(self):
        """Test that close() properly cleans up session resources."""
        client = MockMCPClient("test_server", {})

        # Create a mock session with __aexit__
        mock_session = MagicMock()
        mock_session.__aexit__ = AsyncMock()

        client._session = mock_session
        client._is_connected = True

        await client.close()

        # Verify session's __aexit__ was called
        mock_session.__aexit__.assert_called_once_with(None, None, None)
        assert client._session is None
        assert not client.is_connected

    @pytest.mark.asyncio
    async def test_close_handles_session_exceptions(self):
        """Test that close() handles exceptions from session cleanup gracefully."""
        client = MockMCPClient("test_server", {})

        # Create a mock session that raises exception during close
        mock_session = MagicMock()
        mock_session.__aexit__ = AsyncMock(side_effect=Exception("Session close failed"))

        client._session = mock_session
        client._is_connected = True

        # Should not raise, exception should be logged
        await client.close()

        assert client._session is None
        assert not client.is_connected
