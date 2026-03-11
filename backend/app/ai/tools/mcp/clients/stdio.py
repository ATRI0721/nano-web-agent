"""
Stdio MCP Client - MCP client implementation for stdio transport.
"""

from __future__ import annotations

from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

from app.ai.tools.mcp.clients.base import MCPClient
from app.core.logger import logger


__all__ = [
    "StdioMCPClient",
]


class StdioMCPClient(MCPClient):
    """
    MCP client implementation for stdio transport.

    This client connects to MCP servers using standard input/output,
    typically for local command-line tools and scripts.
    """

    def __init__(self, server_name: str, server_config: dict):
        """
        Initialize the stdio MCP client.

        Args:
            server_name: Name of the MCP server
            server_config: Configuration dictionary with keys:
                - command: Command to run (required)
                - args: List of command arguments (optional)
                - env: Environment variables (optional)
                - working_dir: Working directory (optional)
        """
        super().__init__(server_name, server_config)
        self._validate_config()

    def _validate_config(self) -> None:
        """Validate the stdio client configuration."""
        if not self.server_config.get("command"):
            raise ValueError("stdio transport requires 'command' field in configuration")

    async def _connect_transport(self) -> None:
        """
        Connect to the MCP server using stdio transport.

        Important:
            This method is called from within the lifecycle task, ensuring that all
            __aenter__ calls happen in the same task. The session initialization
            (initialize()) is handled separately by the lifecycle task after this
            method completes.

        Raises:
            ValueError: If command is not specified in configuration
        """
        command = self.server_config["command"]
        args = self.server_config.get("args", [])
        env = self.server_config.get("env")

        logger.debug(f"Starting stdio server: {command} with args: {args}")

        server_params = StdioServerParameters(
            command=command,
            args=args,
            env=env,
        )

        self._client_context = stdio_client(server_params)
        self._read_stream, self._write_stream = await self._client_context.__aenter__()
        self._session = ClientSession(self._read_stream, self._write_stream)
        await self._session.__aenter__()

        logger.debug(f"Stdio transport connected for {self.server_name}")
