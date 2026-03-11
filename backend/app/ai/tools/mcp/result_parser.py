"""
MCP Tool Result Parser - Parse and format MCP tool call results.

This module provides utilities to parse and format results from MCP tool calls,
handling various content types (TextContent, ImageContent, EmbeddedResource, etc.)
and converting them to appropriate string representations for OpenAI format APIs.
"""

from __future__ import annotations

from typing import Any

from mcp.types import (
    CallToolResult,
    TextContent,
    ImageContent,
    EmbeddedResource,
)

from app.core.logger import logger


__all__ = [
    "MCPResultParser",
    "parse_mcp_result",
]


class MCPResultParser:
    """
    Parser for MCP tool call results.

    Handles conversion of CallToolResult objects to string representations
    suitable for OpenAI format APIs, supporting various content types.
    """

    @staticmethod
    def parse_result(result: Any) -> str:
        """
        Parse an MCP tool result and convert to string representation.

        Args:
            result: The result from an MCP tool call. Can be:
                - CallToolResult object
                - dict with 'content' field
                - list of content items
                - string or other basic types

        Returns:
            Formatted string representation of the result

        Examples:
            >>> parser = MCPResultParser()
            >>> # Parse CallToolResult
            >>> result = CallToolResult(
            ...     content=[TextContent(type="text", text="Hello")],
            ...     structuredContent={"data": "value"}
            ... )
            >>> parser.parse_result(result)
            'Hello\\n\\nStructured Data:\\n{"data": "value"}'

            >>> # Parse dict result
            >>> parser.parse_result({
            ...     "content": [{"type": "text", "text": "Result"}],
            ...     "structuredContent": {"key": "value"}
            ... })
            'Result\\n\\nStructured Data:\\n{"key": "value"}'
        """
        if result is None:
            return ""

        # Handle CallToolResult object
        if isinstance(result, CallToolResult):
            return MCPResultParser._parse_call_tool_result(result)

        # Handle dict with content field
        if isinstance(result, dict):
            return MCPResultParser._parse_dict_result(result)

        # Handle list of content items
        if isinstance(result, list):
            return MCPResultParser._parse_content_list(result)

        # Handle basic types
        return str(result)

    @staticmethod
    def _parse_call_tool_result(result: CallToolResult) -> str:
        """
        Parse a CallToolResult object.

        Args:
            result: CallToolResult instance

        Returns:
            Formatted string with content and structured data
        """
        output_parts = []

        # Parse content list
        if result.content:
            content_text = MCPResultParser._parse_content_list(result.content)
            if content_text:
                output_parts.append(content_text)

        # Add structured content if available
        if hasattr(result, "structuredContent") and result.structuredContent:
            structured_text = MCPResultParser._format_structured_content(
                result.structuredContent
            )
            if structured_text:
                output_parts.append(structured_text)

        # Add error indicator
        if hasattr(result, "isError") and result.isError:
            output_parts.append("\n⚠️ Tool execution returned an error")

        return "\n\n".join(output_parts) if output_parts else ""

    @staticmethod
    def _parse_dict_result(result: dict) -> str:
        """
        Parse a dict result (e.g., from JSON serialization).

        Args:
            result: Dictionary with potential 'content' and 'structuredContent' fields

        Returns:
            Formatted string
        """
        output_parts = []

        # Parse content field
        content = result.get("content")
        if content:
            content_text = MCPResultParser._parse_content_list(content)
            if content_text:
                output_parts.append(content_text)

        # Parse structuredContent field
        structured_content = result.get("structuredContent")
        if structured_content:
            structured_text = MCPResultParser._format_structured_content(
                structured_content
            )
            if structured_text:
                output_parts.append(structured_text)

        # Add error indicator
        if result.get("isError"):
            output_parts.append("\n⚠️ Tool execution returned an error")

        return "\n\n".join(output_parts) if output_parts else str(result)

    @staticmethod
    def _parse_content_list(content_list: list) -> str:
        """
        Parse a list of content items.

        Args:
            content_list: List of content objects or dicts

        Returns:
            Concatenated string representation of all content items
        """
        if not content_list:
            return ""

        text_parts = []

        for item in content_list:
            if item is None:
                continue

            # Handle dict content (from JSON serialization)
            if isinstance(item, dict):
                text_parts.append(MCPResultParser._parse_content_dict(item))
            # Handle TextContent object
            elif isinstance(item, TextContent):
                text_parts.append(item.text)
            # Handle ImageContent
            elif isinstance(item, ImageContent):
                text_parts.append(
                    f"[Image: {item.mimeType}, {len(item.data)} bytes]"
                )
            # Handle EmbeddedResource
            elif isinstance(item, EmbeddedResource):
                text_parts.append(
                    MCPResultParser._parse_embedded_resource(item)
                )
            # Handle unknown types
            else:
                text_parts.append(str(item))

        return "\n".join(text_parts)

    @staticmethod
    def _parse_content_dict(content: dict) -> str:
        """
        Parse a content item as dict (from JSON serialization).

        Args:
            content: Dictionary with 'type' field

        Returns:
            String representation
        """
        content_type = content.get("type", "")

        if content_type == "text":
            return content.get("text", "")
        elif content_type == "image":
            data = content.get("data", "")
            mime_type = content.get("mimeType", "unknown")
            return f"[Image: {mime_type}, {len(data)} bytes]"
        elif content_type == "resource":
            resource = content.get("resource", {})
            if isinstance(resource, dict):
                uri = resource.get("uri", "unknown")
                return f"[Resource: {uri}]"
            return f"[Resource: {resource}]"
        else:
            return str(content)

    @staticmethod
    def _parse_embedded_resource(resource: EmbeddedResource) -> str:
        """
        Parse an EmbeddedResource content item.

        Args:
            resource: EmbeddedResource instance

        Returns:
            String representation
        """
        res = resource.resource
        if hasattr(res, "uri"):
            return f"[Resource: {res.uri}]"
        return f"[Resource: {res}]"

    @staticmethod
    def _format_structured_content(structured_content: Any) -> str:
        """
        Format structured content for display.

        Args:
            structured_content: Structured data (dict, list, or other)

        Returns:
            Formatted string representation
        """
        if isinstance(structured_content, dict):
            # Extract 'result' field if it exists (common pattern)
            if "result" in structured_content and len(structured_content) == 1:
                result_value = structured_content["result"]
                if isinstance(result_value, str):
                    return result_value
                return str(result_value)

            # For other dicts, format nicely
            try:
                import json
                return f"Structured Data:\n{json.dumps(structured_content, indent=2, ensure_ascii=False)}"
            except Exception:
                return f"Structured Data:\n{structured_content}"

        elif isinstance(structured_content, list):
            try:
                import json
                return f"Structured Data:\n{json.dumps(structured_content, indent=2, ensure_ascii=False)}"
            except Exception:
                return f"Structured Data:\n{structured_content}"

        return str(structured_content)


# Convenience function for direct usage
def parse_mcp_result(result: Any) -> str:
    """
    Parse an MCP tool result and return formatted string.

    This is a convenience function that creates an MCPResultParser
    instance and calls parse_result on it.

    Args:
        result: The MCP tool result to parse

    Returns:
        Formatted string representation

    Examples:
        >>> result = await mcp_manager.call_tool("my-tool", {"arg": "value"})
        >>> formatted = parse_mcp_result(result)
        >>> print(formatted)
    """
    return MCPResultParser.parse_result(result)
