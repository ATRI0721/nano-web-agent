"""
MCP Configuration - Server configuration and tool filtering logic.

This module handles:
- MCP server configuration loading and validation
- Tool filtering based on include/exclude patterns
"""

from __future__ import annotations

import fnmatch
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, field_validator, model_validator

from app.ai.tools.mcp.clients import TransportType
from app.core.config import config
from app.core.logger import logger


class MCPServerConfig(BaseModel):
    """
    Configuration for a single MCP server with Pydantic validation.

    This model validates that the required fields are present for each transport type:
    - STDIO transport requires: command
    - SSE transport requires: url
    - HTTP transport requires: serverUrl
    """

    name: str
    enabled: bool = True
    transport: TransportType = TransportType.STDIO
    description: str | None = None
    # Stdio transport fields
    command: str | None = None
    args: list[str] = []
    env: dict[str, str] | None = None
    working_dir: str | None = None
    # SSE transport fields
    url: str | None = None
    headers: dict[str, str] | None = None
    # HTTP transport fields
    serverUrl: str | None = None

    @model_validator(mode="after")
    def validate_transport_fields(self) -> "MCPServerConfig":
        """
        Validate that required fields are present for the specified transport type.

        Raises:
            ValueError: If required fields are missing for the transport type
        """
        if self.transport == TransportType.STDIO:
            if not self.command:
                raise ValueError(
                    f"STDIO transport requires 'command' field for server '{self.name}'"
                )
        elif self.transport == TransportType.SSE:
            if not self.url:
                raise ValueError(
                    f"SSE transport requires 'url' field for server '{self.name}'"
                )
        elif self.transport == TransportType.HTTP:
            if not self.serverUrl:
                raise ValueError(
                    f"HTTP transport requires 'serverUrl' field for server '{self.name}'"
                )

        return self

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> MCPServerConfig:
        """
        Create config from dictionary with validation.

        Args:
            data: Dictionary containing server configuration

        Returns:
            Validated MCPServerConfig instance

        Raises:
            ValueError: If validation fails
        """
        # Handle transport type string conversion
        transport_str = data.get("transport", "stdio")
        try:
            transport = TransportType(transport_str)
        except ValueError:
            logger.warning(
                f"Unknown transport type: {transport_str}, using stdio for server '{data.get('name', 'unknown')}'"
            )
            transport = TransportType.STDIO

        # Create config with validation
        config_data = {
            "name": data["name"],
            "enabled": data.get("enabled", True),
            "transport": transport,
            "description": data.get("description"),
            "command": data.get("command"),
            "args": data.get("args", []),
            "env": data.get("env"),
            "working_dir": data.get("working_dir"),
            "url": data.get("url"),
            "headers": data.get("headers"),
            "serverUrl": data.get("serverUrl"),
        }

        try:
            return cls(**config_data)
        except ValueError as e:
            logger.error(f"Failed to validate MCP server config for '{data.get('name')}': {e}")
            raise

    def to_client_config(self) -> dict[str, Any]:
        """
        Convert MCPServerConfig to client configuration dict.

        This method extracts the transport-specific fields needed by MCP clients.

        Returns:
            Dictionary configuration for MCPClient
        """
        client_config = {
            "transport": self.transport.value,
        }

        # Add transport-specific fields
        if self.transport == TransportType.STDIO:
            if self.command:
                client_config["command"] = self.command
            if self.args:
                client_config["args"] = self.args
            if self.env:
                client_config["env"] = self.env
            if self.working_dir:
                client_config["working_dir"] = self.working_dir
        elif self.transport == TransportType.SSE:
            if self.url:
                client_config["url"] = self.url
            if self.headers:
                client_config["headers"] = self.headers
        elif self.transport == TransportType.HTTP:
            if self.serverUrl:
                client_config["serverUrl"] = self.serverUrl
            if self.headers:
                client_config["headers"] = self.headers

        return client_config


class MCPConfigLoader:
    """
    Loader for MCP server configurations and tool filters.

    This class handles loading and parsing YAML configuration files
    for MCP servers and tool filtering rules.
    """

    def __init__(self, config_path: Path | None = None):
        """
        Initialize the MCP configuration loader.

        Args:
            config_path: Path to the MCP servers configuration file.
        """
        self.config_path = config_path or config.MCP_CONFIG_FILE
        self._tool_filters = self._load_tool_filters()

    def _load_tool_filters(self) -> dict[str, Any]:
        """Load tool filtering configuration."""
        if not self.config_path.exists():
            return {"exclude": [], "include": []}

        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f) or {}
            return data.get("tool_filter", {})
        except Exception as e:
            logger.error(f"Error loading tool filters: {e}")
            return {"exclude": [], "include": []}

    def should_include_tool(self, tool_name: str) -> bool:
        """
        Check if a tool should be included based on filters.

        Args:
            tool_name: Name of the tool to check

        Returns:
            True if the tool should be included, False otherwise
        """
        filters = self._tool_filters

        # Guard against None filters
        if filters is None:
            return True

        # Check exclude patterns (handle None case)
        exclude_patterns = filters.get("exclude") or []
        if exclude_patterns:
            for pattern in exclude_patterns:
                if fnmatch.fnmatch(tool_name, pattern):
                    return False

        # Check include patterns (if specified, handle None case)
        include_patterns = filters.get("include") or []
        if include_patterns:
            return any(fnmatch.fnmatch(tool_name, pattern) for pattern in include_patterns)

        return True

    def load_server_configs(self) -> list[MCPServerConfig]:
        """
        Load server configurations from YAML file.

        Returns:
            List of MCPServerConfig objects
        """
        if not self.config_path.exists():
            logger.warning(f"MCP config file not found: {self.config_path}")
            return []

        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f) or {}

            servers_data = data.get("servers", [])
            return [MCPServerConfig.from_dict(s) for s in servers_data]

        except Exception as e:
            logger.error(f"Error loading MCP server configs: {e}")
            return []

    def reload_filters(self) -> None:
        """Reload tool filters from configuration file."""
        self._tool_filters = self._load_tool_filters()
