"""
MCP Client Base Class - Abstract base class for all MCP client implementations.
"""

from __future__ import annotations

import asyncio
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

from mcp.client.session import ClientSession
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
    before_sleep_log,
)

from app.core.config import config
from app.core.logger import logger


__all__ = [
    "MCPClient",
    "MCPToolInfo",
]


@dataclass
class MCPToolInfo:
    """Information about a tool from an MCP server."""
    name: str
    description: str
    input_schema: dict
    server_name: str


class MCPClient(ABC):
    """
    Abstract base class for MCP client implementations.

    Each transport type (stdio, SSE, HTTP) should implement this interface
    to provide a consistent way to interact with MCP servers.

    Lifecycle Management (Plan A - Single Task Lifecycle):
    ----------------------------------------------------
    To avoid AnyIO cancel scope cross-task errors, this implementation uses a
    dedicated lifecycle task that manages the entire connection lifecycle:

    1. The lifecycle task handles all __aenter__ and __aexit__ calls
    2. connect() creates the lifecycle task and waits for it to be ready
    3. close() signals the lifecycle task to shut down and waits for completion

    This ensures that all context manager operations happen in the same task,
    satisfying AnyIO's task affinity requirements for cancel scopes.

    Example usage with async context manager (recommended):

        async with MCPClient.from_server_config(server_config) as client:
            tools = await client.list_tools()
            result = await client.call_tool("tool_name", {"arg": "value"})
        # Connection automatically closed after context

    Example usage with manual connect/close:

        client = MCPClient.from_server_config(server_config)
        try:
            await client.connect()
            tools = await client.list_tools()
            result = await client.call_tool("tool_name", {"arg": "value"})
        finally:
            await client.close()
    """

    def __init__(self, server_name: str, server_config: dict):
        """
        Initialize the MCP client.

        Args:
            server_name: Name of the MCP server
            server_config: Configuration dictionary for the server
        """
        self.server_name = server_name
        self.server_config = server_config
        self._session: ClientSession | None = None
        self._read_stream = None
        self._write_stream = None
        self._client_context = None
        self._is_connected = False

        # Lifecycle task management (Plan A: Single task lifecycle management)
        self._lifecycle_task: asyncio.Task | None = None
        self._lifecycle_ready_event = asyncio.Event()
        self._lifecycle_shutdown_event = asyncio.Event()
        self._lifecycle_lock = asyncio.Lock()
        self._connect_exception: Exception | None = None

    @classmethod
    def from_server_config(cls, server_config: Any) -> MCPClient:
        """
        Create MCP client from MCPServerConfig (factory method).

        Args:
            server_config: MCPServerConfig instance

        Returns:
            Appropriate MCPClient subclass instance
        """
        from app.ai.tools.mcp.clients import create_mcp_client
        client_config = server_config.to_client_config()
        return create_mcp_client(server_config.name, client_config)

    @abstractmethod
    async def _connect_transport(self) -> None:
        """
        Connect to the MCP server using the specific transport protocol.

        This method must be implemented by subclasses to handle the
        connection logic for their specific transport type.
        """
        pass

    async def _lifecycle_main(self) -> None:
        """
        Main lifecycle task that manages the connection context.

        This task runs in the background and handles:
        1. Entering the client context (transport and session)
        2. Waiting for shutdown signal
        3. Exiting the client context (cleanup)

        This ensures that all __aenter__ and __aexit__ calls happen in the
        same task, avoiding AnyIO cancel scope cross-task errors.
        """
        try:
            # Step 1: Enter the transport context and create session
            await self._connect_transport()

            # Step 2: Initialize the session
            if self._session:
                await self._session.initialize()

            # Signal that we're ready
            self._is_connected = True
            self._lifecycle_ready_event.set()
            logger.debug(f"Lifecycle task ready for {self.server_name}")

            # Step 3: Wait for shutdown signal
            await self._lifecycle_shutdown_event.wait()
            logger.debug(f"Lifecycle task received shutdown signal for {self.server_name}")

        except Exception as e:
            logger.error(f"Lifecycle task error for {self.server_name}: {e}")
            self._connect_exception = e
            self._lifecycle_ready_event.set()  # Signal even on error so connect() can proceed
            raise

        finally:
            # Step 4: Cleanup - exit contexts in the same task
            await self._cleanup_in_lifecycle_task()
            logger.debug(f"Lifecycle task completed for {self.server_name}")

    async def _cleanup_in_lifecycle_task(self) -> None:
        """
        Perform cleanup from within the lifecycle task.

        This ensures that __aexit__ is called in the same task as __aenter__.
        """
        self._is_connected = False

        # Close session if it exists
        if self._session:
            try:
                if hasattr(self._session, '__aexit__'):
                    await self._session.__aexit__(None, None, None)
            except Exception as e:
                logger.warning(f"Error closing session for {self.server_name}: {e}")
            finally:
                self._session = None

        # Close client context if it exists
        if self._client_context:
            try:
                if hasattr(self._client_context, '__aexit__'):
                    await self._client_context.__aexit__(None, None, None)
            except Exception as e:
                logger.warning(f"Error closing client context for {self.server_name}: {e}")
            finally:
                self._client_context = None

        # Clear stream references
        self._read_stream = None
        self._write_stream = None

    async def connect(self) -> None:
        """
        Connect to the MCP server with timeout and error handling.

        This method:
        1. Creates and starts a lifecycle task that manages the connection
        2. Waits for the lifecycle task to be ready
        3. Checks for any connection errors

        The lifecycle task handles all __aenter__ and __aexit__ calls in the
        same task context, avoiding AnyIO cancel scope cross-task errors.

        Raises:
            ConnectionError: If connection fails
            TimeoutError: If connection times out
        """
        if self._is_connected:
            return

        async with self._lifecycle_lock:
            # Double-check after acquiring lock
            if self._is_connected:
                return

            # Reset events for new connection
            self._lifecycle_ready_event.clear()
            self._lifecycle_shutdown_event.clear()
            self._connect_exception = None

            try:
                logger.info(f"Connecting to MCP server: {self.server_name}")

                # Create and start the lifecycle task
                self._lifecycle_task = asyncio.create_task(self._lifecycle_main())

                # Wait for the lifecycle task to be ready (with timeout)
                await asyncio.wait_for(
                    self._lifecycle_ready_event.wait(),
                    timeout=config.MCP_TIMEOUT
                )

                # Check if there was a connection exception
                if self._connect_exception:
                    raise self._connect_exception

                if self._is_connected:
                    logger.info(f"Successfully connected to MCP server: {self.server_name}")
                else:
                    raise ConnectionError(f"Connection to {self.server_name} failed without exception")

            except asyncio.TimeoutError as e:
                error_msg = f"Connection timeout to MCP server {self.server_name} after {config.MCP_TIMEOUT}s"
                logger.error(error_msg)
                await self.close()
                raise TimeoutError(error_msg) from e
            except Exception as e:
                error_msg = f"Failed to connect to MCP server {self.server_name}: {e}"
                logger.error(error_msg, extra={
                    "server_name": self.server_name,
                    "error_type": type(e).__name__,
                    "error_details": str(e)
                })
                await self.close()
                raise ConnectionError(error_msg) from e

    async def close(self) -> None:
        """
        Close the MCP client connection and cleanup resources.

        This method:
        1. Signals the lifecycle task to shut down
        2. Waits for the lifecycle task to complete (with timeout)
        3. Cancels the lifecycle task if it doesn't finish in time

        All exceptions are logged but not propagated to ensure cleanup
        completes even if some resources fail to close properly.

        Note:
            By using a lifecycle task, we ensure that all __aenter__ and __aexit__
            calls happen in the same task, avoiding AnyIO cancel scope errors.
        """
        self._is_connected = False

        # Signal the lifecycle task to shut down
        self._lifecycle_shutdown_event.set()

        # Wait for the lifecycle task to complete (with timeout)
        if self._lifecycle_task and not self._lifecycle_task.done():
            try:
                await asyncio.wait_for(
                    self._lifecycle_task,
                    timeout=5.0  # 5 second timeout for cleanup
                )
            except asyncio.TimeoutError:
                logger.warning(f"Lifecycle task for {self.server_name} timed out, cancelling...")
                self._lifecycle_task.cancel()
                try:
                    await self._lifecycle_task
                except asyncio.CancelledError:
                    pass  # Expected when we cancel
            except Exception as e:
                logger.warning(f"Error waiting for lifecycle task for {self.server_name}: {e}")

        # Clear references
        self._lifecycle_task = None
        self._lifecycle_ready_event.clear()
        self._lifecycle_shutdown_event.clear()

    async def list_tools(self) -> list[MCPToolInfo]:
        """
        List all available tools from this server.

        Returns:
            List of MCPToolInfo objects representing available tools

        Raises:
            RuntimeError: If not connected to the server
        """
        if not self._is_connected or not self._session:
            raise RuntimeError(f"Not connected to server: {self.server_name}")

        try:
            response = await self._session.list_tools()

            # Debug: Log the raw response for troubleshooting
            logger.debug(f"Server {self.server_name} list_tools response: {response}")
            logger.debug(f"Response type: {type(response)}")
            if hasattr(response, '__dict__'):
                logger.debug(f"Response attributes: {response.__dict__}")

            # Handle case where response might be None or invalid
            if not response:
                logger.warning(f"Server {self.server_name} returned None response")
                return []

            # Handle case where response.tools might not exist or be None
            if not hasattr(response, 'tools'):
                logger.warning(f"Server {self.server_name} response has no 'tools' attribute")
                return []

            tools_list = response.tools
            if tools_list is None:
                logger.warning(f"Server {self.server_name} returned None tools list")
                return []

            # Ensure tools_list is iterable
            if not isinstance(tools_list, (list, tuple)):
                logger.warning(f"Server {self.server_name} tools is not iterable: {type(tools_list)}")
                return []

            tools = []
            for tool in tools_list:
                # Skip None tools
                if tool is None:
                    logger.warning(f"Server {self.server_name} returned None tool in list")
                    continue

                try:
                    # Validate required tool attributes
                    if not hasattr(tool, 'name'):
                        logger.warning(f"Tool from {self.server_name} missing 'name' attribute")
                        continue

                    if not hasattr(tool, 'inputSchema'):
                        logger.warning(f"Tool {tool.name} from {self.server_name} missing 'inputSchema' attribute")
                        continue

                    tools.append(
                        MCPToolInfo(
                            name=tool.name,
                            description=getattr(tool, 'description', "") or "",
                            input_schema=tool.inputSchema,
                            server_name=self.server_name,
                        )
                    )
                except Exception as e:
                    logger.warning(f"Error processing tool from {self.server_name}: {e}")
                    continue

            if not tools:
                logger.warning(f"Server {self.server_name} has no valid tools")

            return tools
        except Exception as e:
            logger.error(f"Error listing tools from {self.server_name}: {e}")
            raise

    @retry(
        stop=stop_after_attempt(config.MCP_MAX_RETRIES),
        wait=wait_exponential(multiplier=1, min=1, max=4),
        retry=retry_if_exception_type((asyncio.TimeoutError, ConnectionError, OSError)),
        before_sleep=before_sleep_log(logger, logger.level),
        reraise=True,
    )
    async def call_tool(self, tool_name: str, arguments: dict) -> Any:
        """
        Call a tool on this server with retry logic.

        This method will retry on transient errors (timeout, connection errors)
        with exponential backoff: 1s, 2s, 4s

        Args:
            tool_name: Name of the tool to call
            arguments: Arguments to pass to the tool

        Returns:
            Result from the tool execution

        Raises:
            ConnectionError: If not connected to the server
            RuntimeError: If tool execution fails
            TimeoutError: If tool execution times out
        """
        if not self._is_connected or not self._session:
            raise ConnectionError(f"Not connected to server: {self.server_name}")

        try:
            logger.debug(f"Calling tool {tool_name} on {self.server_name}", extra={
                "server_name": self.server_name,
                "tool_name": tool_name,
                "arguments": arguments
            })

            # Call with timeout
            result = await asyncio.wait_for(
                self._session.call_tool(tool_name, arguments),
                timeout=config.MCP_TIMEOUT
            )

            logger.debug(f"Tool {tool_name} executed successfully on {self.server_name}")
            return result

        except asyncio.TimeoutError as e:
            error_msg = f"Tool {tool_name} execution timeout on {self.server_name} after {config.MCP_TIMEOUT}s"
            logger.error(error_msg, extra={
                "server_name": self.server_name,
                "tool_name": tool_name,
                "timeout": config.MCP_TIMEOUT,
                "arguments": arguments
            })
            raise TimeoutError(error_msg) from e

        except Exception as e:
            error_msg = f"Error calling tool {tool_name} on {self.server_name}: {e}"
            logger.error(error_msg, extra={
                "server_name": self.server_name,
                "tool_name": tool_name,
                "error_type": type(e).__name__,
                "arguments": arguments,
                "error_details": str(e)
            })
            raise RuntimeError(error_msg) from e
    @property
    def is_connected(self) -> bool:
        """Check if the connection is active."""
        return self._is_connected

    @property
    def session(self) -> ClientSession | None:
        """Get the underlying client session."""
        return self._session

    async def __aenter__(self) -> MCPClient:
        """
        Async context manager entry.

        Automatically connects to the MCP server when entering the context.

        Returns:
            self: The connected MCP client instance

        Raises:
            ConnectionError: If connection fails
            TimeoutError: If connection times out

        Example:
            async with MCPClient.from_server_config(config) as client:
                tools = await client.list_tools()
        """
        await self.connect()
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: Any
    ) -> None:
        """
        Async context manager exit.

        Automatically closes the connection when exiting the context.

        Args:
            exc_type: Exception type if an exception was raised
            exc_val: Exception value if an exception was raised
            exc_tb: Exception traceback if an exception was raised

        Note:
            Exceptions from close() are logged but not propagated to avoid
            masking the original exception from the context body.
        """
        try:
            await self.close()
        except Exception as e:
            logger.error(f"Error in MCPClient.__aexit__ for {self.server_name}: {e}")
            # Don't re-raise to avoid masking original exception
