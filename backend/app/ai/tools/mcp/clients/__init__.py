"""
MCP Clients - Transport-specific MCP client implementations.

This module provides a factory function to create the appropriate MCP client
based on the transport type specified in the server configuration.
"""

from enum import Enum

from app.ai.tools.mcp.clients.base import MCPClient, MCPToolInfo
from app.ai.tools.mcp.clients.stdio import StdioMCPClient
from app.ai.tools.mcp.clients.streaming_client import (
    StreamingMCPClient,
    StreamingTransportType,
)


class MCPError(Exception):
    """Base exception for MCP-related errors."""
    pass


class TransportType(str, Enum):
    """MCP transport types."""
    STDIO = "stdio"
    SSE = "sse"
    HTTP = "http"


def create_mcp_client(server_name: str, server_config: dict) -> MCPClient:
    """
    Factory function to create the appropriate MCP client based on transport type.

    Args:
        server_name: Name of the MCP server
        server_config: Configuration dictionary containing:
            - transport: Transport type (stdio, sse, http)
            - Additional transport-specific fields

    Returns:
        An instance of the appropriate MCPClient subclass

    Raises:
        ValueError: If transport type is unknown or required fields are missing

    Example:
        >>> config = {
        ...     "transport": "stdio",
        ...     "command": "npx",
        ...     "args": ["-y", "@modelcontextprotocol/server-everything"]
        ... }
        >>> client = create_mcp_client("my-server", config)
        >>> await client.connect()
    """
    transport_str = server_config.get("transport", "stdio")

    try:
        transport = TransportType(transport_str)
    except ValueError:
        raise ValueError(
            f"Unknown transport type: {transport_str}. "
            f"Supported types: {[t.value for t in TransportType]}"
        )

    if transport == TransportType.STDIO:
        return StdioMCPClient(server_name, server_config)
    elif transport in (TransportType.SSE, TransportType.HTTP):
        # Both SSE and HTTP use the unified streaming client
        return StreamingMCPClient(server_name, server_config)
    else:
        raise ValueError(f"Unsupported transport type: {transport}")


__all__ = [
    "MCPClient",
    "MCPToolInfo",
    "TransportType",
    "StdioMCPClient",
    "StreamingMCPClient",
    "StreamingTransportType",
    "create_mcp_client",
    "MCPError",
]
