"""
Streaming MCP Client - Unified MCP client implementation for streaming transports.

This module provides a single client implementation that supports both SSE and HTTP
streaming transports, which use the same underlying protocol but different field names
for the server URL configuration.
"""

from __future__ import annotations

from enum import Enum

from mcp.client.session import ClientSession
from mcp.client.streamable_http import streamablehttp_client

from app.ai.tools.mcp.clients.base import MCPClient
from app.core.logger import logger


__all__ = [
    "StreamingMCPClient",
    "StreamingTransportType",
    "URL_FIELD_MAP",
]


class StreamingTransportType(str, Enum):
    """Streaming transport types supported by this client."""
    SSE = "sse"
    HTTP = "http"


# Field name mapping for different transport types
URL_FIELD_MAP = {
    StreamingTransportType.SSE: "url",
    StreamingTransportType.HTTP: "serverUrl",
}


class StreamingMCPClient(MCPClient):
    """
    Unified MCP client implementation for streaming transports (SSE and HTTP).

    This client connects to MCP servers using HTTP-based streaming protocols.
    Both SSE and HTTP transports use the same underlying streamable_http_client
    from the MCP SDK, but they differ in the configuration field name used for
    the server URL.

    The client automatically selects the appropriate configuration field based
    on the transport_type parameter, providing a unified interface for both
    streaming transport types.

    Supported transports:
        - SSE (Server-Sent Events): Uses 'url' field for server URL
        - HTTP (Streaming HTTP): Uses 'serverUrl' field for server URL

    Attributes:
        server_name: Name of the MCP server
        server_config: Configuration dictionary for the server
        transport_type: The specific streaming transport type (SSE or HTTP)

    Example:
        >>> # SSE configuration
        >>> sse_config = {
        ...     "transport": "sse",
        ...     "url": "https://api.example.com/sse",
        ...     "headers": {"Authorization": "Bearer token"}
        ... }
        >>> sse_client = StreamingMCPClient("my-server", sse_config)
        >>> await sse_client.connect()

        >>> # HTTP configuration
        >>> http_config = {
        ...     "transport": "http",
        ...     "serverUrl": "https://api.example.com/http",
        ...     "headers": {"Authorization": "Bearer token"}
        ... }
        >>> http_client = StreamingMCPClient("my-server", http_config)
        >>> await http_client.connect()
    """

    def __init__(self, server_name: str, server_config: dict):
        """
        Initialize the streaming MCP client.

        Args:
            server_name: Name of the MCP server
            server_config: Configuration dictionary with keys:
                - transport: Transport type ("sse" or "http", required)
                - url: Server URL for SSE transport (required for SSE)
                - serverUrl: Server URL for HTTP transport (required for HTTP)
                - headers: HTTP headers (optional, for both transports)

        Raises:
            ValueError: If transport type is invalid or required fields are missing
        """
        super().__init__(server_name, server_config)

        # Determine and validate transport type
        transport_str = server_config.get("transport", "sse")
        try:
            self.transport_type = StreamingTransportType(transport_str)
        except ValueError:
            raise ValueError(
                f"Invalid transport type: {transport_str}. "
                f"Supported types: {[t.value for t in StreamingTransportType]}"
            )

        self._validate_config()

    def _validate_config(self) -> None:
        """
        Validate the streaming client configuration.

        Ensures that the required URL field (based on transport type) is present
        in the server configuration.

        Raises:
            ValueError: If the required URL field is missing for the transport type
        """
        url_field = URL_FIELD_MAP[self.transport_type]
        url_value = self.server_config.get(url_field)

        if not url_value:
            raise ValueError(
                f"{self.transport_type.value.upper()} transport requires '{url_field}' "
                f"field in configuration. Provided config: {self.server_config}"
            )

    async def _connect_transport(self) -> None:
        """
        Connect to the MCP server using the appropriate streaming transport.

        This method:
        1. Extracts the URL from the appropriate configuration field (based on transport type)
        2. Optionally extracts HTTP headers
        3. Creates a streaming HTTP connection using the MCP SDK's streamablehttp_client
        4. Enters the client context and creates the session with read/write streams

        The underlying implementation is identical for both SSE and HTTP transports;
        only the configuration field name differs.

        Important:
            This method is called from within the lifecycle task, ensuring that all
            __aenter__ calls happen in the same task. The session initialization
            (initialize()) is handled separately by the lifecycle task after this
            method completes.

        Raises:
            ValueError: If the required URL field is not specified in configuration

        Note:
            Both SSE and HTTP transports use the same streamablehttp_client from
            the MCP SDK, as they both use HTTP streaming under the hood.
        """
        # Get the appropriate URL field name based on transport type
        url_field = URL_FIELD_MAP[self.transport_type]
        url = self.server_config[url_field]
        headers = self.server_config.get("headers")

        logger.debug(
            f"Connecting to {self.transport_type.value.upper()} server: {url}"
        )

        # Create the streaming HTTP client context
        # This is the same for both SSE and HTTP transports
        self._client_context = streamablehttp_client(
            url,
            headers=headers,
        )

        # Enter the context and get the read/write streams
        self._read_stream, self._write_stream, _ = await self._client_context.__aenter__()

        # Create and initialize the client session
        self._session = ClientSession(self._read_stream, self._write_stream)
        await self._session.__aenter__()

        logger.debug(
            f"{self.transport_type.value.upper()} transport connected for {self.server_name}"
        )
