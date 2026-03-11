"""
Test MCP Server Configuration Validation with Pydantic.
"""

import pytest
from pydantic import ValidationError

from app.ai.tools.mcp.config import MCPServerConfig
from app.ai.tools.mcp.clients import TransportType


class TestMCPServerConfigValidation:
    """Test MCPServerConfig validation."""

    def test_stdio_config_valid(self):
        """Test valid STDIO configuration."""
        data = {
            "name": "test-stdio",
            "transport": "stdio",
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-everything"],
        }
        config = MCPServerConfig.from_dict(data)
        assert config.name == "test-stdio"
        assert config.transport == TransportType.STDIO
        assert config.command == "npx"
        assert config.args == ["-y", "@modelcontextprotocol/server-everything"]

    def test_sse_config_valid(self):
        """Test valid SSE configuration."""
        data = {
            "name": "test-sse",
            "transport": "sse",
            "url": "http://localhost:3000/sse",
        }
        config = MCPServerConfig.from_dict(data)
        assert config.name == "test-sse"
        assert config.transport == TransportType.SSE
        assert config.url == "http://localhost:3000/sse"

    def test_http_config_valid(self):
        """Test valid HTTP configuration."""
        data = {
            "name": "test-http",
            "transport": "http",
            "serverUrl": "http://localhost:3000/mcp",
        }
        config = MCPServerConfig.from_dict(data)
        assert config.name == "test-http"
        assert config.transport == TransportType.HTTP
        assert config.serverUrl == "http://localhost:3000/mcp"

    def test_stdio_missing_command(self):
        """Test STDIO configuration without command raises error."""
        data = {
            "name": "test-stdio-invalid",
            "transport": "stdio",
        }
        with pytest.raises(ValueError) as exc_info:
            MCPServerConfig.from_dict(data)
        assert "command" in str(exc_info.value)
        assert "test-stdio-invalid" in str(exc_info.value)

    def test_sse_missing_url(self):
        """Test SSE configuration without url raises error."""
        data = {
            "name": "test-sse-invalid",
            "transport": "sse",
        }
        with pytest.raises(ValueError) as exc_info:
            MCPServerConfig.from_dict(data)
        assert "url" in str(exc_info.value)
        assert "test-sse-invalid" in str(exc_info.value)

    def test_http_missing_server_url(self):
        """Test HTTP configuration without serverUrl raises error."""
        data = {
            "name": "test-http-invalid",
            "transport": "http",
        }
        with pytest.raises(ValueError) as exc_info:
            MCPServerConfig.from_dict(data)
        assert "serverUrl" in str(exc_info.value)
        assert "test-http-invalid" in str(exc_info.value)

    def test_unknown_transport_defaults_to_stdio(self):
        """Test unknown transport type defaults to STDIO."""
        data = {
            "name": "test-unknown",
            "transport": "unknown",
            "command": "node",
        }
        config = MCPServerConfig.from_dict(data)
        assert config.transport == TransportType.STDIO

    def test_to_client_config_stdio(self):
        """Test to_client_config for STDIO transport."""
        config = MCPServerConfig(
            name="test",
            transport=TransportType.STDIO,
            command="npx",
            args=["-y", "server"],
            env={"KEY": "value"},
            working_dir="/tmp",
        )
        client_config = config.to_client_config()
        assert client_config["transport"] == "stdio"
        assert client_config["command"] == "npx"
        assert client_config["args"] == ["-y", "server"]
        assert client_config["env"] == {"KEY": "value"}
        assert client_config["working_dir"] == "/tmp"

    def test_to_client_config_sse(self):
        """Test to_client_config for SSE transport."""
        config = MCPServerConfig(
            name="test",
            transport=TransportType.SSE,
            url="http://localhost:3000/sse",
            headers={"Authorization": "Bearer token"},
        )
        client_config = config.to_client_config()
        assert client_config["transport"] == "sse"
        assert client_config["url"] == "http://localhost:3000/sse"
        assert client_config["headers"] == {"Authorization": "Bearer token"}

    def test_to_client_config_http(self):
        """Test to_client_config for HTTP transport."""
        config = MCPServerConfig(
            name="test",
            transport=TransportType.HTTP,
            serverUrl="http://localhost:3000/mcp",
            headers={"Authorization": "Bearer token"},
        )
        client_config = config.to_client_config()
        assert client_config["transport"] == "http"
        assert client_config["serverUrl"] == "http://localhost:3000/mcp"
        assert client_config["headers"] == {"Authorization": "Bearer token"}

    def test_enabled_field(self):
        """Test enabled field defaults to True."""
        data = {
            "name": "test-enabled",
            "transport": "stdio",
            "command": "node",
        }
        config = MCPServerConfig.from_dict(data)
        assert config.enabled is True

        data["enabled"] = False
        config = MCPServerConfig.from_dict(data)
        assert config.enabled is False

    def test_description_field(self):
        """Test optional description field."""
        data = {
            "name": "test-description",
            "transport": "stdio",
            "command": "node",
            "description": "Test server",
        }
        config = MCPServerConfig.from_dict(data)
        assert config.description == "Test server"
