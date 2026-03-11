"""
MCP Tool Adapter - Adapts MCP tools to the Tool interface.

This module provides the MCPTool class which wraps MCP server tools
to make them compatible with the local tool registry.
"""

from typing import Any

from app.ai.tools.base import Tool
from app.application.schema.message import ToolExecutionMessage
from app.ai.tools.mcp.clients import MCPToolInfo


class MCPTool(Tool):
    """
    Adapter for MCP tools to integrate with the Tool interface.

    This class wraps an MCPToolInfo and provides the Tool interface
    needed for registration with the tool registry.
    """

    def __init__(self, tool_info: MCPToolInfo):
        """
        Initialize the MCP tool adapter.

        Args:
            tool_info: Information about the MCP tool
        """
        self._tool_info = tool_info
        # Use dash instead of colon to comply with OpenAI API naming rules
        # OpenAI only allows: a-zA-Z0-9_-
        self._name = f"{tool_info.server_name}-{tool_info.name}"

    @property
    def name(self) -> str:
        """Get the qualified tool name (server-tool)."""
        return self._name

    @property
    def description(self) -> str:
        """Get the tool description."""
        return self._tool_info.description

    @property
    def parameters(self) -> dict[str, Any]:
        """Get the tool input schema."""
        return self._tool_info.input_schema

    async def execute(self, execution_message: ToolExecutionMessage, **kwargs: Any) -> str:
        """
        Execute the tool via the MCP manager.

        Args:
            execution_message: Tool execution message with context
            **kwargs: Tool arguments

        Returns:
            Tool execution result as string

        Raises:
            RuntimeError: If tool execution fails
        """
        from app.core.container import container
        from app.ai.tools.mcp.result_parser import parse_mcp_result

        mcp_manager = container.mcp_manager()

        try:
            result = await mcp_manager.call_tool(self._name, kwargs)
            # Use the result parser to handle various MCP result formats
            return parse_mcp_result(result)
        except Exception as e:
            raise RuntimeError(f"MCP tool execution failed: {e}") from e
