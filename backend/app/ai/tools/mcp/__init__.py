"""
MCP (Model Context Protocol) Tools Integration

This package provides integration with MCP servers, allowing tools from
remote MCP servers to be registered and used alongside native tools.

Usage:
    # Using DI container (recommended)
    from app.core.container import container
    from app.ai.tools.registry import tool_registry

    mcp_manager = container.mcp_manager()
    await mcp_manager.initialize()
    await mcp_manager.register_to_registry(tool_registry)
    await mcp_manager.close()

    # Using global instance (for backward compatibility)
    from app.ai.tools.mcp import mcp_manager
    from app.ai.tools.registry import tool_registry

    await mcp_manager.initialize()
    await mcp_manager.register_to_registry(tool_registry)
    await mcp_manager.close()
"""

from app.ai.tools.mcp.manager import (
    MCPClientManager,
    MCPServerConfig,
    mcp_manager,
)
from app.ai.tools.mcp.clients import MCPToolInfo
from app.ai.tools.mcp.tools import MCPTool
from app.ai.tools.mcp.result_parser import (
    MCPResultParser,
    parse_mcp_result,
)

__all__ = [
    # Client Manager
    "MCPClientManager",
    "MCPServerConfig",
    "MCPToolInfo",
    "mcp_manager",
    # Tool Adapter
    "MCPTool",
    # Result Parser
    "MCPResultParser",
    "parse_mcp_result",
]
