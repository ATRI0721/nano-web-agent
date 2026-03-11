"""Unit tests for app.ai.schema module.

This test suite covers:
- AgentMessage class serialization and deserialization
- ToolCall class functionality
- AgentRequest/AgentResponse classes
- ToolResult class
- serialize_message/deserialize_message functions
- db_to_agent_schema function
- Error handling and edge cases
"""

import json
import pytest
from typing import Any
from unittest.mock import Mock

from app.ai.schema import (
    AgentMessage,
    AgentRequest,
    AgentResponse,
    ToolCall,
    ToolResult,
    deserialize_message,
    deserialize_messages,
    db_to_agent_schema,
)
from app.database.schema import Message as DBMessage, ToolCall as DBToolCall, ToolResult as DBToolResult


class TestAgentMessage:
    """Test suite for AgentMessage base class."""

    def test_agent_message_init(self):
        """Test AgentMessage initialization with valid parameters."""
        message = AgentMessage(role="user", content="Hello")
        assert message.role == "user"
        assert message.content == "Hello"

    def test_agent_message_init_with_empty_content(self):
        """Test AgentMessage initialization with empty content."""
        message = AgentMessage(role="system", content="")
        assert message.role == "system"
        assert message.content == ""

    def test_agent_message_to_dict(self):
        """Test AgentMessage.to_dict() method converts message to dictionary."""
        message = AgentMessage(role="user", content="Test message")
        result = message.to_dict()
        assert result == {
            "role": "user",
            "content": "Test message"
        }

    def test_agent_message_to_dict_with_none_content(self):
        """Test AgentMessage.to_dict() handles None content gracefully."""
        message = AgentMessage(role="user", content=None)
        result = message.to_dict()
        assert result == {
            "role": "user",
            "content": ""
        }

    def test_agent_message_valid_roles(self):
        """Test AgentMessage accepts all valid role types."""
        valid_roles = ["system", "assistant", "user", "tool"]
        for role in valid_roles:
            message = AgentMessage(role=role, content="test")
            assert message.role == role


class TestToolCall:
    """Test suite for ToolCall class."""

    def test_tool_call_init(self):
        """Test ToolCall initialization with valid parameters."""
        tool_call = ToolCall(
            id="call_123",
            name="weather",
            arguments={"city": "Beijing"}
        )
        assert tool_call.id == "call_123"
        assert tool_call.name == "weather"
        assert tool_call.arguments == {"city": "Beijing"}

    def test_tool_call_to_dict(self):
        """Test ToolCall.to_dict() converts to OpenAI format."""
        tool_call = ToolCall(
            id="call_123",
            name="web_search",
            arguments={"query": "test", "limit": 5}
        )
        result = tool_call.to_dict()
        assert result["id"] == "call_123"
        assert result["type"] == "function"
        assert result["function"]["name"] == "web_search"
        assert isinstance(result["function"]["arguments"], str)

        # Verify JSON serialization of arguments
        parsed_args = json.loads(result["function"]["arguments"])
        assert parsed_args == {"query": "test", "limit": 5}

    def test_tool_call_to_dict_with_empty_arguments(self):
        """Test ToolCall.to_dict() handles empty arguments."""
        tool_call = ToolCall(
            id="call_456",
            name="test_tool",
            arguments={}
        )
        result = tool_call.to_dict()
        assert result["function"]["arguments"] == "{}"
        parsed_args = json.loads(result["function"]["arguments"])
        assert parsed_args == {}

    def test_tool_call_to_dict_with_complex_arguments(self):
        """Test ToolCall.to_dict() handles complex nested arguments."""
        tool_call = ToolCall(
            id="call_789",
            name="complex_tool",
            arguments={
                "nested": {"key": "value"},
                "list": [1, 2, 3],
                "boolean": True,
                "null": None
            }
        )
        result = tool_call.to_dict()
        parsed_args = json.loads(result["function"]["arguments"])
        assert parsed_args["nested"]["key"] == "value"
        assert parsed_args["list"] == [1, 2, 3]
        assert parsed_args["boolean"] is True
        assert parsed_args["null"] is None


class TestAgentRequest:
    """Test suite for AgentRequest class."""

    def test_agent_request_init_user_role(self):
        """Test AgentRequest initialization with user role."""
        request = AgentRequest(role="user", content="User message")
        assert request.role == "user"
        assert request.content == "User message"

    def test_agent_request_init_system_role(self):
        """Test AgentRequest initialization with system role."""
        request = AgentRequest(role="system", content="System prompt")
        assert request.role == "system"
        assert request.content == "System prompt"

    def test_agent_request_default_role(self):
        """Test AgentRequest defaults to user role."""
        request = AgentRequest(content="Default role test")
        assert request.role == "user"

    def test_agent_request_to_dict_user(self):
        """Test AgentRequest.to_dict() for user role."""
        request = AgentRequest(role="user", content="Hello AI")
        result = request.to_dict()
        assert result == {
            "role": "user",
            "content": "Hello AI"
        }

    def test_agent_request_to_dict_system(self):
        """Test AgentRequest.to_dict() for system role."""
        request = AgentRequest(role="system", content="You are helpful")
        result = request.to_dict()
        assert result == {
            "role": "system",
            "content": "You are helpful"
        }

    def test_agent_request_to_dict_empty_content(self):
        """Test AgentRequest.to_dict() with empty content."""
        request = AgentRequest(role="user", content="")
        result = request.to_dict()
        assert result["content"] == ""


class TestAgentResponse:
    """Test suite for AgentResponse class."""

    def test_agent_response_init(self):
        """Test AgentResponse initialization."""
        response = AgentResponse(
            role="assistant",
            content="AI response",
            type="text"
        )
        assert response.role == "assistant"
        assert response.content == "AI response"
        assert response.type == "text"
        assert response.tool_calls == []

    def test_agent_response_default_values(self):
        """Test AgentResponse uses default values."""
        response = AgentResponse(content="Test")
        assert response.role == "assistant"
        assert response.type == "text"
        assert response.tool_calls == []

    def test_agent_response_with_tool_calls(self):
        """Test AgentResponse with tool calls."""
        tool_calls = [
            ToolCall(id="call_1", name="tool1", arguments={"arg": "value1"}),
            ToolCall(id="call_2", name="tool2", arguments={"arg": "value2"}),
        ]
        response = AgentResponse(
            content="",
            type="tool_calls",
            tool_calls=tool_calls
        )
        assert len(response.tool_calls) == 2
        assert response.tool_calls[0].name == "tool1"
        assert response.tool_calls[1].name == "tool2"

    def test_agent_response_to_dict_text(self):
        """Test AgentResponse.to_dict() for text type."""
        response = AgentResponse(
            content="Text response",
            type="text"
        )
        result = response.to_dict()
        assert result == {
            "role": "assistant",
            "content": "Text response"
        }
        assert "tool_calls" not in result

    def test_agent_response_to_dict_with_tool_calls(self):
        """Test AgentResponse.to_dict() includes tool_calls when present."""
        tool_calls = [
            ToolCall(id="call_1", name="weather", arguments={"city": "Tokyo"})
        ]
        response = AgentResponse(
            content="Checking weather",
            type="tool_calls",
            tool_calls=tool_calls
        )
        result = response.to_dict()
        assert result["role"] == "assistant"
        assert result["content"] == "Checking weather"
        assert "tool_calls" in result
        assert len(result["tool_calls"]) == 1
        assert result["tool_calls"][0]["function"]["name"] == "weather"

    def test_agent_response_to_dict_no_tool_calls(self):
        """Test AgentResponse.to_dict() excludes tool_calls when empty."""
        response = AgentResponse(
            content="No tools",
            type="text",
            tool_calls=[]
        )
        result = response.to_dict()
        assert "tool_calls" not in result

    def test_agent_response_finish_type(self):
        """Test AgentResponse with finish type."""
        response = AgentResponse(
            content="Task complete",
            type="finish"
        )
        assert response.type == "finish"
        result = response.to_dict()
        assert result["content"] == "Task complete"


class TestToolResult:
    """Test suite for ToolResult class."""

    def test_tool_result_init(self):
        """Test ToolResult initialization."""
        result = ToolResult(
            role="tool",
            content="Tool output",
            tool_call_id="call_123"
        )
        assert result.role == "tool"
        assert result.content == "Tool output"
        assert result.tool_call_id == "call_123"

    def test_tool_result_default_values(self):
        """Test ToolResult uses default values."""
        result = ToolResult(content="Result")
        assert result.role == "tool"
        assert result.tool_call_id == ""

    def test_tool_result_to_dict(self):
        """Test ToolResult.to_dict() conversion."""
        result = ToolResult(
            content="Execution successful",
            tool_call_id="call_abc"
        )
        dict_result = result.to_dict()
        assert dict_result == {
            "role": "tool",
            "content": "Execution successful",
            "tool_call_id": "call_abc"
        }

    def test_tool_result_to_dict_empty_content(self):
        """Test ToolResult.to_dict() with empty content."""
        result = ToolResult(
            content="",
            tool_call_id="call_empty"
        )
        dict_result = result.to_dict()
        assert dict_result["content"] == ""

    def test_tool_result_to_dict_none_content(self):
        """Test ToolResult.to_dict() with None content."""
        result = ToolResult(
            content=None,
            tool_call_id="call_none"
        )
        dict_result = result.to_dict()
        assert dict_result["content"] == ""


class TestDeserializeMessage:
    """Test suite for deserialize_message function."""

    def test_deserialize_user_message(self):
        """Test deserializing a user message."""
        data = {
            "role": "user",
            "content": "Hello, how are you?"
        }
        result = deserialize_message(data)
        assert isinstance(result, AgentRequest)
        assert result.role == "user"
        assert result.content == "Hello, how are you?"

    def test_deserialize_system_message(self):
        """Test deserializing a system message."""
        data = {
            "role": "system",
            "content": "You are a helpful assistant."
        }
        result = deserialize_message(data)
        assert isinstance(result, AgentRequest)
        assert result.role == "system"
        assert result.content == "You are a helpful assistant."

    def test_deserialize_assistant_text_message(self):
        """Test deserializing an assistant text message."""
        data = {
            "role": "assistant",
            "content": "I'm doing well, thank you!"
        }
        result = deserialize_message(data)
        assert isinstance(result, AgentResponse)
        assert result.role == "assistant"
        assert result.content == "I'm doing well, thank you!"
        assert result.tool_calls == []

    def test_deserialize_assistant_with_tool_calls(self):
        """Test deserializing an assistant message with tool calls."""
        data = {
            "role": "assistant",
            "content": "Let me check the weather for you.",
            "tool_calls": [
                {
                    "id": "call_1",
                    "type": "function",
                    "function": {
                        "name": "weather",
                        "arguments": json.dumps({"city": "Beijing"})
                    }
                }
            ]
        }
        result = deserialize_message(data)
        assert isinstance(result, AgentResponse)
        assert len(result.tool_calls) == 1
        assert result.tool_calls[0].name == "weather"
        assert result.tool_calls[0].arguments == {"city": "Beijing"}

    def test_deserialize_tool_result(self):
        """Test deserializing a tool result message."""
        data = {
            "role": "tool",
            "content": "Weather in Beijing: 25°C",
            "tool_call_id": "call_1"
        }
        result = deserialize_message(data)
        assert isinstance(result, ToolResult)
        assert result.role == "tool"
        assert result.content == "Weather in Beijing: 25°C"
        assert result.tool_call_id == "call_1"

    def test_deserialize_invalid_input_type(self):
        """Test deserialize_message raises ValueError for non-dict input."""
        with pytest.raises(ValueError, match="Message data must be a dictionary"):
            deserialize_message("not a dict")

    def test_deserialize_missing_role(self):
        """Test deserialize_message raises ValueError when role is missing."""
        data = {"content": "test"}
        with pytest.raises(ValueError, match="Message role is required"):
            deserialize_message(data)

    def test_deserialize_empty_role(self):
        """Test deserialize_message raises ValueError when role is empty."""
        data = {"role": "", "content": "test"}
        with pytest.raises(ValueError, match="Message role is required"):
            deserialize_message(data)

    def test_deserialize_unknown_role(self):
        """Test deserialize_message handles unknown role with base AgentMessage."""
        data = {
            "role": "unknown_role",
            "content": "test content"
        }
        result = deserialize_message(data)
        assert isinstance(result, AgentMessage)
        assert result.role == "unknown_role"

    def test_deserialize_tool_call_invalid_json(self):
        """Test deserialize_message handles invalid JSON in tool call arguments."""
        data = {
            "role": "assistant",
            "content": "Test",
            "tool_calls": [
                {
                    "id": "call_1",
                    "type": "function",
                    "function": {
                        "name": "test_tool",
                        "arguments": "invalid json {{{"
                    }
                }
            ]
        }
        result = deserialize_message(data)
        # Should skip tool call with invalid JSON but still return response
        assert isinstance(result, AgentResponse)
        assert len(result.tool_calls) == 0

    def test_deserialize_tool_call_missing_fields(self):
        """Test deserialize_message handles tool calls with missing fields."""
        data = {
            "role": "assistant",
            "content": "Test",
            "tool_calls": [
                {
                    "id": "call_1",
                    "function": {
                        "name": "test_tool"
                        # Missing arguments
                    }
                }
            ]
        }
        result = deserialize_message(data)
        # Should handle gracefully and still return response
        assert isinstance(result, AgentResponse)
        assert len(result.tool_calls) == 0

    def test_deserialize_message_default_content(self):
        """Test deserialize_message uses empty string for missing content."""
        data = {"role": "user"}
        result = deserialize_message(data)
        assert result.content == ""

    def test_deserialize_multiple_tool_calls(self):
        """Test deserializing multiple tool calls."""
        data = {
            "role": "assistant",
            "content": "Executing tools",
            "tool_calls": [
                {
                    "id": "call_1",
                    "type": "function",
                    "function": {
                        "name": "weather",
                        "arguments": json.dumps({"city": "Beijing"})
                    }
                },
                {
                    "id": "call_2",
                    "type": "function",
                    "function": {
                        "name": "web_search",
                        "arguments": json.dumps({"query": "test"})
                    }
                }
            ]
        }
        result = deserialize_message(data)
        assert len(result.tool_calls) == 2
        assert result.tool_calls[0].name == "weather"
        assert result.tool_calls[1].name == "web_search"


class TestDeserializeMessages:
    """Test suite for deserialize_messages function."""

    def test_deserialize_messages_empty_list(self):
        """Test deserialize_messages with empty list."""
        result = deserialize_messages([])
        assert result == []

    def test_deserialize_messages_single_message(self):
        """Test deserialize_messages with single message."""
        data = [
            {"role": "user", "content": "Hello"}
        ]
        result = deserialize_messages(data)
        assert len(result) == 1
        assert isinstance(result[0], AgentRequest)

    def test_deserialize_messages_multiple_types(self):
        """Test deserialize_messages with mixed message types."""
        data = [
            {"role": "system", "content": "You are helpful"},
            {"role": "user", "content": "Hello"},
            {"role": "assistant", "content": "Hi there!"},
        ]
        result = deserialize_messages(data)
        assert len(result) == 3
        assert result[0].role == "system"
        assert result[1].role == "user"
        assert result[2].role == "assistant"

    def test_deserialize_messages_with_invalid_message(self):
        """Test deserialize_messages skips invalid messages."""
        data = [
            {"role": "user", "content": "Valid message"},
            "invalid message",
            {"role": "assistant", "content": "Another valid"},
        ]
        result = deserialize_messages(data)
        # Should skip the invalid message but continue processing
        assert len(result) == 2
        assert result[0].role == "user"
        assert result[1].role == "assistant"

    def test_deserialize_messages_all_invalid(self):
        """Test deserialize_messages with all invalid messages."""
        data = [
            "not a dict",
            {"content": "missing role"},
            None,
        ]
        result = deserialize_messages(data)
        assert result == []

    def test_deserialize_messages_preserves_order(self):
        """Test deserialize_messages preserves message order."""
        data = [
            {"role": "user", "content": "First"},
            {"role": "assistant", "content": "Second"},
            {"role": "user", "content": "Third"},
        ]
        result = deserialize_messages(data)
        assert result[0].content == "First"
        assert result[1].content == "Second"
        assert result[2].content == "Third"


class TestDbToAgentSchema:
    """Test suite for db_to_agent_schema function."""

    @pytest.fixture
    def mock_db_message_user(self):
        """Create a mock database user message."""
        msg = Mock(spec=DBMessage)
        msg.role = "user"
        msg.content = "User question"
        msg.tool_calls = []
        return msg

    @pytest.fixture
    def mock_db_message_system(self):
        """Create a mock database system message."""
        msg = Mock(spec=DBMessage)
        msg.role = "system"
        msg.content = "System prompt"
        msg.tool_calls = []
        return msg

    @pytest.fixture
    def mock_db_message_assistant(self):
        """Create a mock database assistant message."""
        msg = Mock(spec=DBMessage)
        msg.role = "assistant"
        msg.content = "Assistant response"
        return msg

    @pytest.fixture
    def mock_tool_call(self):
        """Create a mock tool call."""
        tc = Mock(spec=DBToolCall)
        tc.tool_call_id = "call_123"
        tc.name = "weather"
        tc.arguments = {"city": "Beijing"}
        return tc

    @pytest.fixture
    def mock_tool_result(self):
        """Create a mock tool result."""
        tr = Mock(spec=DBToolResult)
        tr.content = "25°C, sunny"
        return tr

    def test_db_to_agent_schema_empty_list(self):
        """Test db_to_agent_schema with empty message list."""
        result = db_to_agent_schema([])
        assert result == []

    def test_db_to_agent_schema_user_message(self, mock_db_message_user):
        """Test converting user message from database schema."""
        result = db_to_agent_schema([mock_db_message_user])
        assert len(result) == 1
        assert isinstance(result[0], AgentRequest)
        assert result[0].role == "user"
        assert result[0].content == "User question"

    def test_db_to_agent_schema_system_message(self, mock_db_message_system):
        """Test converting system message from database schema."""
        result = db_to_agent_schema([mock_db_message_system])
        assert len(result) == 1
        assert isinstance(result[0], AgentRequest)
        assert result[0].role == "system"
        assert result[0].content == "System prompt"

    def test_db_to_agent_schema_assistant_message(self, mock_db_message_assistant):
        """Test converting assistant message from database schema."""
        mock_db_message_assistant.tool_calls = []
        result = db_to_agent_schema([mock_db_message_assistant])
        assert len(result) == 1
        assert isinstance(result[0], AgentResponse)
        assert result[0].role == "assistant"
        assert result[0].content == "Assistant response"

    def test_db_to_agent_schema_assistant_with_tool_calls(
        self, mock_db_message_assistant, mock_tool_call
    ):
        """Test converting assistant message with tool calls."""
        mock_db_message_assistant.tool_calls = [mock_tool_call]
        result = db_to_agent_schema([mock_db_message_assistant])
        assert len(result) == 1
        assert isinstance(result[0], AgentResponse)
        assert len(result[0].tool_calls) == 1
        assert result[0].tool_calls[0].name == "weather"
        assert result[0].tool_calls[0].arguments == {"city": "Beijing"}

    def test_db_to_agent_schema_assistant_with_tool_result(
        self, mock_db_message_assistant, mock_tool_call, mock_tool_result
    ):
        """Test converting assistant message with tool results."""
        mock_tool_call.tool_result = mock_tool_result
        mock_db_message_assistant.tool_calls = [mock_tool_call]
        result = db_to_agent_schema([mock_db_message_assistant])
        # Should have assistant response and tool result
        assert len(result) == 2
        assert isinstance(result[0], AgentResponse)
        assert isinstance(result[1], ToolResult)
        assert result[1].tool_call_id == "call_123"
        assert result[1].content == "25°C, sunny"

    def test_db_to_agent_schema_multiple_messages(
        self, mock_db_message_user, mock_db_message_assistant
    ):
        """Test converting multiple messages."""
        mock_db_message_assistant.tool_calls = []
        result = db_to_agent_schema([
            mock_db_message_user,
            mock_db_message_assistant
        ])
        assert len(result) == 2
        assert result[0].role == "user"
        assert result[1].role == "assistant"

    def test_db_to_agent_schema_invalid_role(self):
        """Test db_to_agent_schema with invalid role raises error."""
        msg = Mock(spec=DBMessage)
        msg.role = "invalid_role"
        msg.content = "test"
        msg.tool_calls = []

        with pytest.raises(ValueError, match="Invalid message role"):
            db_to_agent_schema([msg])

    def test_db_to_agent_schema_message_with_none_content(self):
        """Test db_to_agent_schema handles None content."""
        msg = Mock(spec=DBMessage)
        msg.role = "user"
        msg.content = None
        msg.tool_calls = []
        result = db_to_agent_schema([msg])
        assert len(result) == 1
        assert result[0].content == ""

    def test_db_to_agent_schema_empty_tool_calls(
        self, mock_db_message_assistant
    ):
        """Test db_to_agent_schema with empty tool calls list."""
        mock_db_message_assistant.tool_calls = []
        result = db_to_agent_schema([mock_db_message_assistant])
        assert len(result) == 1
        assert len(result[0].tool_calls) == 0

    def test_db_to_agent_schema_multiple_tool_calls(
        self, mock_db_message_assistant, mock_tool_call, mock_tool_result
    ):
        """Test db_to_agent_schema with multiple tool calls."""
        tc2 = Mock(spec=DBToolCall)
        tc2.tool_call_id = "call_456"
        tc2.name = "web_search"
        tc2.arguments = {"query": "test"}
        tc2.tool_result = None

        mock_tool_call.tool_result = mock_tool_result
        mock_db_message_assistant.tool_calls = [mock_tool_call, tc2]
        result = db_to_agent_schema([mock_db_message_assistant])
        # Assistant response + 1 tool result (second tool has no result)
        assert len(result) == 2
        assert result[0].tool_calls[0].name == "weather"
        assert result[0].tool_calls[1].name == "web_search"
        assert isinstance(result[1], ToolResult)

    def test_db_to_agent_schema_tool_call_without_result(
        self, mock_db_message_assistant, mock_tool_call
    ):
        """Test db_to_agent_schema with tool call that has no result."""
        mock_tool_call.tool_result = None
        mock_db_message_assistant.tool_calls = [mock_tool_call]
        result = db_to_agent_schema([mock_db_message_assistant])
        # Should only have assistant response, no tool result
        assert len(result) == 1
        assert isinstance(result[0], AgentResponse)
        assert len(result[0].tool_calls) == 1

    def test_db_to_agent_schema_handles_attribute_error(self):
        """Test db_to_agent_schema handles messages with missing attributes."""
        msg = Mock(spec=["role"])  # Missing content and tool_calls
        msg.role = "user"

        # Should skip invalid message
        result = db_to_agent_schema([msg])
        assert len(result) == 0

    def test_db_to_agent_schema_conversation_flow(
        self, mock_db_message_system, mock_db_message_user,
        mock_db_message_assistant, mock_tool_call, mock_tool_result
    ):
        """Test converting a complete conversation flow."""
        mock_db_message_assistant.tool_calls = []

        messages = [
            mock_db_message_system,
            mock_db_message_user,
            mock_db_message_assistant,
        ]
        result = db_to_agent_schema(messages)
        assert len(result) == 3
        assert result[0].role == "system"
        assert result[1].role == "user"
        assert result[2].role == "assistant"


class TestEdgeCasesAndErrorHandling:
    """Test suite for edge cases and error handling."""

    def test_agent_message_with_unicode_content(self):
        """Test AgentMessage handles Unicode characters."""
        message = AgentMessage(
            role="user",
            content="Hello 你好 🎉"
        )
        result = message.to_dict()
        assert result["content"] == "Hello 你好 🎉"

    def test_tool_call_with_special_characters_in_arguments(self):
        """Test ToolCall handles special characters in arguments."""
        tool_call = ToolCall(
            id="call_1",
            name="test",
            arguments={"text": "Special chars: \"quotes\", \n newlines"}
        )
        result = tool_call.to_dict()
        parsed = json.loads(result["function"]["arguments"])
        assert parsed["text"] == "Special chars: \"quotes\", \n newlines"

    def test_deserialize_message_with_extra_fields(self):
        """Test deserialize_message ignores extra fields."""
        data = {
            "role": "user",
            "content": "test",
            "extra_field": "ignored",
            "another_field": 123
        }
        result = deserialize_message(data)
        assert isinstance(result, AgentRequest)
        assert result.content == "test"
        assert not hasattr(result, "extra_field")

    def test_deserialize_message_empty_tool_call_list(self):
        """Test deserialize_message with empty tool_calls list."""
        data = {
            "role": "assistant",
            "content": "test",
            "tool_calls": []
        }
        result = deserialize_message(data)
        assert isinstance(result, AgentResponse)
        assert len(result.tool_calls) == 0

    def test_tool_result_very_long_content(self):
        """Test ToolResult handles very long content."""
        long_content = "x" * 10000
        result = ToolResult(
            content=long_content,
            tool_call_id="call_1"
        )
        assert result.content == long_content
        dict_result = result.to_dict()
        assert dict_result["content"] == long_content

    def test_agent_response_type_validation(self):
        """Test AgentResponse accepts valid types."""
        valid_types = ["text", "tool_calls", "finish"]
        for msg_type in valid_types:
            response = AgentResponse(content="test", type=msg_type)
            assert response.type == msg_type

    def test_db_to_agent_schema_mixed_valid_invalid(self, mock_db_message_user):
        """Test db_to_agent_schema filters out invalid messages."""
        invalid_msg = Mock(spec=DBMessage)
        invalid_msg.role = "invalid"
        invalid_msg.content = "test"
        invalid_msg.tool_calls = []

        with pytest.raises(ValueError):
            db_to_agent_schema([mock_db_message_user, invalid_msg])

    def test_serialize_deserialize_roundtrip(self):
        """Test roundtrip serialization/deserialization."""
        original = AgentRequest(role="user", content="Test message")
        serialized = original.to_dict()
        deserialized = deserialize_message(serialized)
        assert deserialized.role == original.role
        assert deserialized.content == original.content

    def test_agent_response_roundtrip_with_tools(self):
        """Test roundtrip for AgentResponse with tool calls."""
        original = AgentResponse(
            content="Using tools",
            type="tool_calls",
            tool_calls=[
                ToolCall(id="call_1", name="test", arguments={"arg": "value"})
            ]
        )
        serialized = original.to_dict()
        deserialized = deserialize_message(serialized)
        assert deserialized.role == "assistant"
        assert len(deserialized.tool_calls) == 1
        assert deserialized.tool_calls[0].name == "test"

    def test_multiple_messages_batch_roundtrip(self):
        """Test batch roundtrip serialization/deserialization."""
        original_messages = [
            AgentRequest(role="system", content="System"),
            AgentRequest(role="user", content="Hello"),
            AgentResponse(role="assistant", content="Hi"),
        ]
        serialized = [msg.to_dict() for msg in original_messages]
        deserialized = deserialize_messages(serialized)
        assert len(deserialized) == 3
        assert all(isinstance(msg, AgentMessage) for msg in deserialized)


class TestDataclassFieldDefaults:
    """Test suite for dataclass field default values."""

    def test_agent_message_field_defaults(self):
        """Test AgentMessage has correct field defaults."""
        message = AgentMessage(role="user")
        assert message.content == ""

    def test_agent_request_field_defaults(self):
        """Test AgentRequest has correct field defaults."""
        request = AgentRequest()
        assert request.role == "user"
        assert request.content == ""

    def test_agent_response_field_defaults(self):
        """Test AgentResponse has correct field defaults."""
        response = AgentResponse()
        assert response.role == "assistant"
        assert response.type == "text"
        assert response.tool_calls == []

    def test_tool_result_field_defaults(self):
        """Test ToolResult has correct field defaults."""
        result = ToolResult()
        assert result.role == "tool"
        assert result.content == ""
        assert result.tool_call_id == ""

    def test_tool_call_required_fields(self):
        """Test ToolCall requires all fields."""
        with pytest.raises(TypeError):
            ToolCall(id="call_1", name="test")  # Missing arguments
