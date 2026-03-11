"""
Unit tests for MCPTool adapter.

This test suite verifies that the MCPTool class properly implements
the Tool interface and can be registered to the tool registry.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.ai.tools.mcp.tools import MCPTool
from app.ai.tools.mcp.clients import MCPToolInfo
from app.application.schema.message import ToolExecutionMessage


class TestMCPTool:
    """Test suite for MCPTool adapter functionality."""

    def test_mcp_tool_initialization(self):
        """Test that MCPTool can be initialized with MCPToolInfo."""
        tool_info = MCPToolInfo(
            name="test_tool",
            description="A test tool",
            input_schema={"type": "object", "properties": {}},
            server_name="test_server"
        )

        tool = MCPTool(tool_info)

        assert tool.name == "test_server-test_tool"
        assert tool.description == "A test tool"
        assert tool.parameters == {"type": "object", "properties": {}}

    def test_mcp_tool_name_property(self):
        """Test the name property returns qualified name."""
        tool_info = MCPToolInfo(
            name="read_file",
            description="Read a file",
            input_schema={"type": "object"},
            server_name="filesystem"
        )

        tool = MCPTool(tool_info)
        assert tool.name == "filesystem-read_file"

    def test_mcp_tool_description_property(self):
        """Test the description property."""
        tool_info = MCPToolInfo(
            name="tool",
            description="Test description",
            input_schema={},
            server_name="server"
        )

        tool = MCPTool(tool_info)
        assert tool.description == "Test description"

    def test_mcp_tool_parameters_property(self):
        """Test the parameters property returns input schema."""
        schema = {
            "type": "object",
            "properties": {
                "path": {"type": "string"},
                "encoding": {"type": "string"}
            },
            "required": ["path"]
        }
        tool_info = MCPToolInfo(
            name="tool",
            description="Tool",
            input_schema=schema,
            server_name="server"
        )

        tool = MCPTool(tool_info)
        assert tool.parameters == schema

    @pytest.mark.asyncio
    async def test_mcp_tool_execute_with_dict_result(self):
        """Test execute() with dict result containing content."""
        tool_info = MCPToolInfo(
            name="test_tool",
            description="Test tool",
            input_schema={},
            server_name="test_server"
        )

        tool = MCPTool(tool_info)
        execution_message = MagicMock(spec=ToolExecutionMessage)

        # Create mock result
        mock_result = {
            "content": [
                {"type": "text", "text": "Line 1"},
                {"type": "text", "text": "Line 2"}
            ]
        }

        # Import the module and patch the global mcp_manager
        import app.ai.tools.mcp.manager as manager_module
        original_manager = manager_module.mcp_manager

        # Create a mock manager
        mock_manager = MagicMock()
        mock_manager.call_tool = AsyncMock(return_value=mock_result)
        manager_module.mcp_manager = mock_manager

        try:
            result = await tool.execute(execution_message, arg1="value1")

            # Should join text content
            assert result == "Line 1\nLine 2"
            mock_manager.call_tool.assert_called_once_with(
                "test_server-test_tool",
                {"arg1": "value1"}
            )
        finally:
            # Restore original manager
            manager_module.mcp_manager = original_manager

    @pytest.mark.asyncio
    async def test_mcp_tool_execute_with_string_result(self):
        """Test execute() with simple string result."""
        tool_info = MCPToolInfo(
            name="test_tool",
            description="Test tool",
            input_schema={},
            server_name="test_server"
        )

        tool = MCPTool(tool_info)
        execution_message = MagicMock(spec=ToolExecutionMessage)

        # Import and patch the global mcp_manager
        import app.ai.tools.mcp.manager as manager_module
        original_manager = manager_module.mcp_manager

        mock_manager = MagicMock()
        mock_manager.call_tool = AsyncMock(return_value="simple result")
        manager_module.mcp_manager = mock_manager

        try:
            result = await tool.execute(execution_message)

            assert result == "simple result"
            mock_manager.call_tool.assert_called_once()
        finally:
            manager_module.mcp_manager = original_manager

    @pytest.mark.asyncio
    async def test_mcp_tool_execute_with_dict_content_string(self):
        """Test execute() when content is a string."""
        tool_info = MCPToolInfo(
            name="test_tool",
            description="Test tool",
            input_schema={},
            server_name="test_server"
        )

        tool = MCPTool(tool_info)
        execution_message = MagicMock(spec=ToolExecutionMessage)

        mock_result = {
            "content": "Direct string content"
        }

        # Import and patch the global mcp_manager
        import app.ai.tools.mcp.manager as manager_module
        original_manager = manager_module.mcp_manager

        mock_manager = MagicMock()
        mock_manager.call_tool = AsyncMock(return_value=mock_result)
        manager_module.mcp_manager = mock_manager

        try:
            result = await tool.execute(execution_message)

            assert result == "Direct string content"
        finally:
            manager_module.mcp_manager = original_manager

    @pytest.mark.asyncio
    async def test_mcp_tool_execute_with_dict_without_content(self):
        """Test execute() when result is dict without content key."""
        tool_info = MCPToolInfo(
            name="test_tool",
            description="Test tool",
            input_schema={},
            server_name="test_server"
        )

        tool = MCPTool(tool_info)
        execution_message = MagicMock(spec=ToolExecutionMessage)

        mock_result = {"data": "value", "status": "ok"}

        # Import and patch the global mcp_manager
        import app.ai.tools.mcp.manager as manager_module
        original_manager = manager_module.mcp_manager

        mock_manager = MagicMock()
        mock_manager.call_tool = AsyncMock(return_value=mock_result)
        manager_module.mcp_manager = mock_manager

        try:
            result = await tool.execute(execution_message)

            # Should convert entire dict to string
            assert "data" in result
            assert "value" in result
        finally:
            manager_module.mcp_manager = original_manager

    @pytest.mark.asyncio
    async def test_mcp_tool_execute_error_handling(self):
        """Test execute() handles errors properly."""
        tool_info = MCPToolInfo(
            name="test_tool",
            description="Test tool",
            input_schema={},
            server_name="test_server"
        )

        tool = MCPTool(tool_info)
        execution_message = MagicMock(spec=ToolExecutionMessage)

        with patch('app.ai.tools.mcp.manager.mcp_manager') as mock_manager:
            mock_manager.call_tool = AsyncMock(side_effect=ConnectionError("Server unavailable"))

            with pytest.raises(RuntimeError, match="MCP tool execution failed"):
                await tool.execute(execution_message)

    @pytest.mark.asyncio
    async def test_mcp_tool_execute_with_complex_content_list(self):
        """Test execute() with mixed content types in list."""
        tool_info = MCPToolInfo(
            name="test_tool",
            description="Test tool",
            input_schema={},
            server_name="test_server"
        )

        tool = MCPTool(tool_info)
        execution_message = MagicMock(spec=ToolExecutionMessage)

        mock_result = {
            "content": [
                {"type": "text", "text": "Text content"},
                {"type": "image", "data": "base64data"},
                "plain string item"
            ]
        }

        # Import and patch the global mcp_manager
        import app.ai.tools.mcp.manager as manager_module
        original_manager = manager_module.mcp_manager

        mock_manager = MagicMock()
        mock_manager.call_tool = AsyncMock(return_value=mock_result)
        manager_module.mcp_manager = mock_manager

        try:
            result = await tool.execute(execution_message)

            # Should convert all items to strings and join
            assert "Text content" in result
            assert "plain string item" in result
        finally:
            manager_module.mcp_manager = original_manager

    def test_mcp_tool_to_schema(self):
        """Test that MCPTool can be converted to OpenAI schema format."""
        tool_info = MCPToolInfo(
            name="test_tool",
            description="Test description",
            input_schema={
                "type": "object",
                "properties": {
                    "param1": {"type": "string"}
                }
            },
            server_name="test_server"
        )

        tool = MCPTool(tool_info)
        schema = tool.to_schema()

        assert schema["type"] == "function"
        assert schema["function"]["name"] == "test_server-test_tool"
        assert schema["function"]["description"] == "Test description"
        assert schema["function"]["parameters"]["type"] == "object"

    @pytest.mark.asyncio
    async def test_mcp_tool_parameter_validation(self):
        """Test that MCPTool parameters are validated correctly."""
        tool_info = MCPToolInfo(
            name="test_tool",
            description="Test tool",
            input_schema={
                "type": "object",
                "properties": {
                    "required_param": {"type": "string"},
                    "optional_param": {"type": "integer"}
                },
                "required": ["required_param"]
            },
            server_name="test_server"
        )

        tool = MCPTool(tool_info)

        # Valid parameters
        errors = tool.validate_params({"required_param": "value"})
        assert len(errors) == 0

        # Missing required parameter
        errors = tool.validate_params({})
        assert len(errors) > 0
        assert any("required_param" in error for error in errors)
