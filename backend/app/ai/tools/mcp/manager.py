"""
MCP Client Manager - Manages connections to multiple MCP servers.

This module provides functionality to:
- Connect to multiple MCP servers (stdio, SSE, and HTTP transports)
- List available tools from connected servers
- Execute tool calls on remote MCP servers
- Register MCP tools to a tool registry
"""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

from app.ai.tools.mcp.clients import MCPClient, MCPToolInfo, create_mcp_client
from app.ai.tools.mcp.config import MCPServerConfig, MCPConfigLoader
from app.core.config import config
from app.core.logger import logger


class MCPClientManager:
    """
    Manager for multiple MCP server connections.

    This class:
    - Loads MCP server configurations
    - Manages connection lifecycle for multiple servers
    - Provides a unified interface for tool discovery and execution
    - Registers MCP tools to tool registries
    """

    def __init__(self, config_path: Path | None = None):
        """
        Initialize the MCP client manager.

        Args:
            config_path: Path to the MCP servers configuration file.
        """
        self.config_loader = MCPConfigLoader(config_path)
        self._servers: dict[str, MCPClient] = {}
        self._all_tools: dict[str, tuple[MCPToolInfo, MCPClient]] = {}

    async def initialize(self) -> None:
        """
        Initialize connections to all enabled MCP servers.

        This method:
        1. Loads server configurations
        2. Connects to all enabled servers
        3. Discovers and registers available tools
        """
        logger.info("Initializing MCP client manager...")

        server_configs = self.config_loader.load_server_configs()
        enabled_configs = [c for c in server_configs if c.enabled]

        if not enabled_configs:
            logger.info("No enabled MCP servers found")
            return

        # Connect to servers using factory method
        connection_tasks = []
        for server_config in enabled_configs:
            # Use factory method to create appropriate client
            client_config = server_config.to_client_config()
            client = create_mcp_client(server_config.name, client_config)
            self._servers[server_config.name] = client
            connection_tasks.append(self._connect_with_retry(client))

        results = await asyncio.gather(*connection_tasks, return_exceptions=True)

        # Count successful connections
        success_count = sum(1 for r in results if r is True)
        logger.info(f"Connected to {success_count}/{len(enabled_configs)} MCP servers")

        # Discover tools from connected servers
        await self._discover_tools()

    async def _connect_with_retry(self, client: MCPClient) -> bool:
        """
        Connect to a server with retry logic.

        Note: This method uses manual connect/close for compatibility with
        the existing manager architecture. For individual client usage,
        prefer using async context manager syntax:

            async with MCPClient.from_server_config(config) as client:
                # Use client here
                pass
        """
        max_retries = max(1, config.MCP_MAX_RETRIES)  # Ensure at least 1 retry
        retry_delay = config.MCP_RETRY_DELAY

        for attempt in range(max_retries):
            try:
                await client.connect()
                return True
            except (ConnectionError, ValueError) as e:
                # Don't retry configuration or connection errors
                logger.error(
                    f"Configuration/Connection error for {client.server_name}: {e}. "
                    f"Not retrying."
                )
                return False
            except Exception as e:
                if attempt < max_retries - 1:
                    logger.warning(
                        f"Failed to connect to {client.server_name} "
                        f"(attempt {attempt + 1}/{max_retries}): {e}. "
                        f"Retrying in {retry_delay}s..."
                    )
                    await asyncio.sleep(retry_delay)
                else:
                    logger.error(
                        f"Failed to connect to {client.server_name} "
                        f"after {max_retries} attempts: {e}"
                    )
                    return False

        return False  # Fallback if max_retries is 0

    async def _discover_tools(self) -> None:
        """Discover all available tools from connected servers."""
        self._all_tools.clear()

        for server_name, client in self._servers.items():
            if not client.is_connected:
                continue

            try:
                tools = await client.list_tools()

                # Guard against None return
                if tools is None:
                    logger.error(f"Client {server_name} returned None tools list")
                    continue

                # Ensure tools is iterable
                if not isinstance(tools, (list, tuple)):
                    logger.error(f"Client {server_name} returned non-iterable tools: {type(tools)}")
                    continue

                for tool in tools:
                    # Skip None tools
                    if tool is None:
                        logger.warning(f"Server {server_name} returned None tool")
                        continue

                    if self.config_loader.should_include_tool(tool.name):
                        # Create qualified tool name: server_name-tool_name
                        # Use dash to comply with OpenAI API naming rules (only a-zA-Z0-9_- allowed)
                        qualified_name = f"{server_name}-{tool.name}"
                        self._all_tools[qualified_name] = (tool, client)
                        logger.debug(f"Registered tool: {qualified_name}")
                    else:
                        logger.debug(f"Filtered out tool: {tool.name}")
            except Exception as e:
                logger.error(f"Error discovering tools from {server_name}: {e}")

        logger.info(f"Discovered {len(self._all_tools)} MCP tools total")

    def get_all_tools(self) -> dict[str, MCPToolInfo]:
        """Get all discovered tools (without connection info)."""
        return {name: info for name, (info, _) in self._all_tools.items()}

    async def call_tool(self, tool_name: str, arguments: dict[str, Any]) -> Any:
        """
        Call a tool by its qualified name.

        Args:
            tool_name: Qualified tool name (server_name-tool_name) or just tool_name
            arguments: Tool arguments

        Returns:
            Tool execution result

        Raises:
            KeyError: If tool not found
            ConnectionError: If server not connected
            RuntimeError: If tool execution fails
        """
        logger.debug(f"[MCP Manager] Looking for tool: '{tool_name}', available tools: {list(self._all_tools.keys())}")

        # Try exact match first
        if tool_name in self._all_tools:
            tool_info, client = self._all_tools[tool_name]
            logger.debug(f"[MCP Manager] Found tool '{tool_name}', calling original name: '{tool_info.name}'")
            return await client.call_tool(tool_info.name, arguments)

        # Try to find tool by name only (without server prefix)
        for qualified_name, (tool_info, client) in self._all_tools.items():
            if tool_info.name == tool_name:
                logger.debug(f"[MCP Manager] Found tool by original name '{tool_name}', qualified name: '{qualified_name}'")
                return await client.call_tool(tool_info.name, arguments)

        logger.error(f"[MCP Manager] Tool not found: '{tool_name}'. Available tools: {list(self._all_tools.keys())}")
        raise KeyError(f"Tool not found: {tool_name}")

    def get_tool_connection(self, tool_name: str) -> MCPClient | None:
        """Get the server connection for a given tool name."""
        if tool_name in self._all_tools:
            return self._all_tools[tool_name][1]
        return None

    async def close(self) -> None:
        """Close all server connections."""
        logger.info("Closing all MCP connections...")

        # Close connections sequentially to avoid task group issues
        for server_name, client in self._servers.items():
            try:
                logger.debug(f"Closing MCP connection: {server_name}")
                await client.close()
            except Exception as e:
                logger.warning(f"Error closing MCP connection {server_name}: {e}")

        self._servers.clear()
        self._all_tools.clear()

        logger.info("All MCP connections closed")

    @property
    def tool_count(self) -> int:
        """Get the total number of discovered tools."""
        return len(self._all_tools)

    @property
    def server_count(self) -> int:
        """Get the number of connected servers."""
        return sum(1 for client in self._servers.values() if client.is_connected)

    async def register_to_registry(self, registry) -> int:
        """
        Register all discovered MCP tools to the given ToolRegistry.

        Args:
            registry: The ToolRegistry instance to register tools with.

        Returns:
            The number of tools registered.
        """
        from app.ai.tools.mcp.tools import MCPTool

        count = 0
        for qualified_name, (tool_info, _) in self._all_tools.items():
            try:
                registry.register(MCPTool(tool_info))
                count += 1
                logger.debug(f"Registered MCP tool: {qualified_name}")
            except Exception as e:
                logger.error(f"Failed to register MCP tool {qualified_name}: {e}")

        logger.info(f"Registered {count}/{len(self._all_tools)} MCP tools to registry")
        return count


# ============================================================================
# Module-level singleton instance
# ============================================================================

mcp_manager = MCPClientManager()
