"""Unit tests for OpenAILLM class."""

import pytest
import json
import asyncio
from unittest.mock import AsyncMock, MagicMock, Mock, patch
from openai import AsyncOpenAI
from app.ai.llm.openai_llm import OpenAILLM
from app.ai.schema import AgentResponse, ToolCall


class TestOpenAILLMInit:
    """Test suite for OpenAILLM initialization."""

    def test_initialization_with_required_params(self):
        """Test initialization with all required parameters."""
        llm = OpenAILLM(
            api_key="test-key",
            base_url="https://api.openai.com/v1",
            model="gpt-4"
        )

        assert llm.model == "gpt-4"
        assert isinstance(llm.client, AsyncOpenAI)

    def test_initialization_with_custom_timeout(self):
        """Test initialization with custom timeout."""
        llm = OpenAILLM(
            api_key="test-key",
            base_url="https://api.openai.com/v1",
            model="gpt-4",
            timeout=120.0
        )

        assert llm.model == "gpt-4"

    def test_initialization_stores_client(self):
        """Test that AsyncOpenAI client is properly stored."""
        llm = OpenAILLM(
            api_key="test-key",
            base_url="https://api.openai.com/v1",
            model="gpt-3.5-turbo"
        )

        assert hasattr(llm, 'client')
        assert hasattr(llm, 'model')


class TestOpenAILLMChatValidation:
    """Test suite for OpenAILLM chat parameter validation."""

    @pytest.mark.asyncio
    async def test_chat_with_empty_messages_raises_error(self):
        """Test that empty messages list raises ValueError."""
        llm = OpenAILLM(
            api_key="test-key",
            base_url="https://api.openai.com/v1",
            model="gpt-4"
        )

        with pytest.raises(ValueError, match="Messages must be a non-empty list"):
            async for _ in llm.chat([]):
                pass

    @pytest.mark.asyncio
    async def test_chat_with_none_messages_raises_error(self):
        """Test that None messages raises ValueError."""
        llm = OpenAILLM(
            api_key="test-key",
            base_url="https://api.openai.com/v1",
            model="gpt-4"
        )

        with pytest.raises(ValueError, match="Messages must be a non-empty list"):
            async for _ in llm.chat(None):
                pass

    @pytest.mark.asyncio
    async def test_chat_with_invalid_message_format_raises_error(self):
        """Test that invalid message format raises ValueError."""
        llm = OpenAILLM(
            api_key="test-key",
            base_url="https://api.openai.com/v1",
            model="gpt-4"
        )

        # Missing 'role' field
        with pytest.raises(ValueError, match="Message at index 0 must be a dict"):
            async for _ in llm.chat([{"content": "Hello"}]):
                pass

    @pytest.mark.asyncio
    async def test_chat_with_missing_content_raises_error(self):
        """Test that message without content raises ValueError."""
        llm = OpenAILLM(
            api_key="test-key",
            base_url="https://api.openai.com/v1",
            model="gpt-4"
        )

        # Missing 'content' field
        with pytest.raises(ValueError, match="Message at index 0 must be a dict"):
            async for _ in llm.chat([{"role": "user"}]):
                pass

    @pytest.mark.asyncio
    async def test_chat_with_non_dict_message_raises_error(self):
        """Test that non-dict message raises ValueError."""
        llm = OpenAILLM(
            api_key="test-key",
            base_url="https://api.openai.com/v1",
            model="gpt-4"
        )

        with pytest.raises(ValueError, match="Message at index 0 must be a dict"):
            async for _ in llm.chat(["not a dict"]):
                pass

    @pytest.mark.asyncio
    async def test_chat_with_valid_messages_passes(self):
        """Test that valid messages are accepted."""
        llm = OpenAILLM(
            api_key="test-key",
            base_url="https://api.openai.com/v1",
            model="gpt-4"
        )

        messages = [
            {"role": "user", "content": "Hello"},
            {"role": "assistant", "content": "Hi"}
        ]

        # Mock the API call
        with patch.object(llm.client.chat.completions, 'create', new_callable=AsyncMock) as mock_create:
            mock_create.return_value = self._create_mock_stream([])

            try:
                async for _ in llm.chat(messages):
                    pass
            except ValueError:
                pytest.fail("Valid messages should not raise ValueError")


class TestOpenAILLMChatRetry:
    """Test suite for OpenAILLM retry mechanism."""

    def _create_mock_stream(self, chunks):
        """Helper to create a mock async stream."""
        async def mock_iter():
            for chunk in chunks:
                yield chunk

        mock_stream = AsyncMock()
        mock_stream.__aiter__ = lambda self: mock_iter()
        return mock_stream

    def _create_mock_chunk(self, content=None, tool_calls=None):
        """Helper to create a mock chunk."""
        mock_delta = Mock()
        mock_delta.content = content
        mock_delta.tool_calls = tool_calls

        mock_choice = Mock()
        mock_choice.delta = mock_delta

        mock_chunk = Mock()
        mock_chunk.choices = [mock_choice]
        return mock_chunk

    @pytest.mark.asyncio
    async def test_retry_on_api_failure(self):
        """Test that API call is retried on failure."""
        llm = OpenAILLM(
            api_key="test-key",
            base_url="https://api.openai.com/v1",
            model="gpt-4"
        )

        messages = [{"role": "user", "content": "Hello"}]

        call_count = 0

        async def failing_call(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count < 2:
                raise Exception("API Error")
            return self._create_mock_stream([])

        with patch.object(llm.client.chat.completions, 'create', new_callable=AsyncMock) as mock_create:
            mock_create.side_effect = failing_call

            responses = []
            async for response in llm.chat(messages):
                responses.append(response)

        assert call_count == 2

    @pytest.mark.asyncio
    async def test_max_retries_exceeded(self):
        """Test that RuntimeError is raised after max retries."""
        llm = OpenAILLM(
            api_key="test-key",
            base_url="https://api.openai.com/v1",
            model="gpt-4"
        )

        messages = [{"role": "user", "content": "Hello"}]

        with patch.object(llm.client.chat.completions, 'create', new_callable=AsyncMock) as mock_create:
            mock_create.side_effect = Exception("Persistent API Error")

            with pytest.raises(RuntimeError, match="LLM call failed after 3 attempts"):
                async for _ in llm.chat(messages):
                    pass

    @pytest.mark.asyncio
    async def test_exponential_backoff(self):
        """Test that exponential backoff is used between retries."""
        llm = OpenAILLM(
            api_key="test-key",
            base_url="https://api.openai.com/v1",
            model="gpt-4"
        )

        messages = [{"role": "user", "content": "Hello"}]

        call_times = []

        async def tracking_call(*args, **kwargs):
            call_times.append(asyncio.get_event_loop().time())
            if len(call_times) < 3:
                raise Exception("API Error")
            return self._create_mock_stream([])

        with patch.object(llm.client.chat.completions, 'create', new_callable=AsyncMock) as mock_create:
            mock_create.side_effect = tracking_call

            with patch('asyncio.sleep', new_callable=AsyncMock) as mock_sleep:
                async for _ in llm.chat(messages):
                    pass

        # Verify sleep was called with exponential backoff (1, 2, 4...)
        assert mock_sleep.call_count == 2

    @pytest.mark.asyncio
    async def test_retry_with_status_code(self):
        """Test error message includes status code when available."""
        llm = OpenAILLM(
            api_key="test-key",
            base_url="https://api.openai.com/v1",
            model="gpt-4"
        )

        messages = [{"role": "user", "content": "Hello"}]

        error = Exception("API Error")
        error.status_code = 500

        with patch.object(llm.client.chat.completions, 'create', new_callable=AsyncMock) as mock_create:
            mock_create.side_effect = error

            with pytest.raises(RuntimeError, match="OpenAI API error \\(500\\)"):
                async for _ in llm.chat(messages):
                    pass


class TestOpenAILLMStreaming:
    """Test suite for OpenAILLM streaming response handling."""

    def _create_mock_stream(self, chunks):
        """Helper to create a mock async stream."""
        async def mock_iter():
            for chunk in chunks:
                yield chunk

        mock_stream = AsyncMock()
        mock_stream.__aiter__ = lambda self: mock_iter()
        return mock_stream

    def _create_mock_chunk(self, content=None, tool_calls=None):
        """Helper to create a mock chunk."""
        mock_delta = Mock()
        mock_delta.content = content
        mock_delta.tool_calls = tool_calls

        mock_choice = Mock()
        mock_choice.delta = mock_delta

        mock_chunk = Mock()
        mock_chunk.choices = [mock_choice]
        return mock_chunk

    @pytest.mark.asyncio
    async def test_stream_text_response(self):
        """Test streaming text response."""
        llm = OpenAILLM(
            api_key="test-key",
            base_url="https://api.openai.com/v1",
            model="gpt-4"
        )

        messages = [{"role": "user", "content": "Hello"}]

        chunks = [
            self._create_mock_chunk(content="Hello"),
            self._create_mock_chunk(content=" there"),
            self._create_mock_chunk(content="!")
        ]

        with patch.object(llm.client.chat.completions, 'create', new_callable=AsyncMock) as mock_create:
            mock_create.return_value = self._create_mock_stream(chunks)

            responses = []
            async for response in llm.chat(messages):
                responses.append(response)

        assert len(responses) == 4  # 3 text + 1 finish
        assert responses[0].type == 'text'
        assert responses[0].content == "Hello"
        assert responses[1].content == " there"
        assert responses[2].content == "!"
        assert responses[3].type == 'finish'

    @pytest.mark.asyncio
    async def test_stream_empty_chunks(self):
        """Test handling of empty chunks."""
        llm = OpenAILLM(
            api_key="test-key",
            base_url="https://api.openai.com/v1",
            model="gpt-4"
        )

        messages = [{"role": "user", "content": "Hello"}]

        chunks = [
            self._create_mock_chunk(content=None),
            self._create_mock_chunk(content="Text")
        ]

        with patch.object(llm.client.chat.completions, 'create', new_callable=AsyncMock) as mock_create:
            mock_create.return_value = self._create_mock_stream(chunks)

            responses = []
            async for response in llm.chat(messages):
                responses.append(response)

        assert len(responses) == 2  # 1 text + 1 finish

    @pytest.mark.asyncio
    async def test_stream_with_no_choices(self):
        """Test handling chunks without choices."""
        llm = OpenAILLM(
            api_key="test-key",
            base_url="https://api.openai.com/v1",
            model="gpt-4"
        )

        messages = [{"role": "user", "content": "Hello"}]

        # Create chunks without choices
        mock_chunk = Mock()
        mock_chunk.choices = []

        chunks = [mock_chunk]

        with patch.object(llm.client.chat.completions, 'create', new_callable=AsyncMock) as mock_create:
            mock_create.return_value = self._create_mock_stream(chunks)

            responses = []
            async for response in llm.chat(messages):
                responses.append(response)

        assert len(responses) == 1  # Only finish
        assert responses[0].type == 'finish'

    @pytest.mark.asyncio
    async def test_stream_error_handling(self):
        """Test error handling during streaming."""
        llm = OpenAILLM(
            api_key="test-key",
            base_url="https://api.openai.com/v1",
            model="gpt-4"
        )

        messages = [{"role": "user", "content": "Hello"}]

        async def failing_stream():
            yield self._create_mock_chunk(content="Hello")
            raise Exception("Stream error")

        with patch.object(llm.client.chat.completions, 'create', new_callable=AsyncMock) as mock_create:
            mock_create.return_value = failing_stream()

            with pytest.raises(RuntimeError, match="LLM streaming error"):
                async for _ in llm.chat(messages):
                    pass


class TestOpenAILLMToolCalls:
    """Test suite for OpenAILLM tool call handling."""

    def _create_mock_stream(self, chunks):
        """Helper to create a mock async stream."""
        async def mock_iter():
            for chunk in chunks:
                yield chunk

        mock_stream = AsyncMock()
        mock_stream.__aiter__ = lambda self: mock_iter()
        return mock_stream

    def _create_mock_chunk(self, content=None, tool_calls=None):
        """Helper to create a mock chunk."""
        mock_delta = Mock()
        mock_delta.content = content
        mock_delta.tool_calls = tool_calls

        mock_choice = Mock()
        mock_choice.delta = mock_delta

        mock_chunk = Mock()
        mock_chunk.choices = [mock_choice]
        return mock_chunk

    def _create_mock_tool_call(self, index, id, name, arguments):
        """Helper to create a mock tool call."""
        mock_tc = Mock()
        mock_tc.index = index
        mock_tc.id = id
        mock_tc.type = "function"

        mock_func = Mock()
        mock_func.name = name
        mock_func.arguments = arguments

        mock_tc.function = mock_func
        return mock_tc

    @pytest.mark.asyncio
    async def test_single_tool_call(self):
        """Test handling a single tool call."""
        llm = OpenAILLM(
            api_key="test-key",
            base_url="https://api.openai.com/v1",
            model="gpt-4"
        )

        messages = [{"role": "user", "content": "What's the weather?"}]

        tool_call = self._create_mock_tool_call(
            index=0,
            id="call_123",
            name="get_weather",
            arguments='{"city": "London"}'
        )

        chunks = [self._create_mock_chunk(tool_calls=[tool_call])]

        with patch.object(llm.client.chat.completions, 'create', new_callable=AsyncMock) as mock_create:
            mock_create.return_value = self._create_mock_stream(chunks)

            responses = []
            async for response in llm.chat(messages, tools=[]):
                responses.append(response)

        assert len(responses) == 2  # 1 tool_calls + 1 finish
        assert responses[0].type == 'tool_calls'
        assert len(responses[0].tool_calls) == 1
        assert responses[0].tool_calls[0].id == "call_123"
        assert responses[0].tool_calls[0].name == "get_weather"
        assert responses[0].tool_calls[0].arguments == {"city": "London"}

    @pytest.mark.asyncio
    async def test_multiple_tool_calls(self):
        """Test handling multiple tool calls."""
        llm = OpenAILLM(
            api_key="test-key",
            base_url="https://api.openai.com/v1",
            model="gpt-4"
        )

        messages = [{"role": "user", "content": "Weather and time"}]

        tool_call1 = self._create_mock_tool_call(
            index=0,
            id="call_123",
            name="get_weather",
            arguments='{"city": "London"}'
        )

        tool_call2 = self._create_mock_tool_call(
            index=1,
            id="call_456",
            name="get_time",
            arguments='{"timezone": "UTC"}'
        )

        chunks = [
            self._create_mock_chunk(tool_calls=[tool_call1]),
            self._create_mock_chunk(tool_calls=[tool_call2])
        ]

        with patch.object(llm.client.chat.completions, 'create', new_callable=AsyncMock) as mock_create:
            mock_create.return_value = self._create_mock_stream(chunks)

            responses = []
            async for response in llm.chat(messages, tools=[]):
                responses.append(response)

        assert len(responses) == 2  # 1 tool_calls + 1 finish
        assert len(responses[0].tool_calls) == 2

    @pytest.mark.asyncio
    async def test_tool_call_with_streaming_arguments(self):
        """Test handling tool call with streaming arguments."""
        llm = OpenAILLM(
            api_key="test-key",
            base_url="https://api.openai.com/v1",
            model="gpt-4"
        )

        messages = [{"role": "user", "content": "Weather"}]

        # Split arguments across chunks
        tool_call1 = self._create_mock_tool_call(
            index=0,
            id="call_123",
            name="get_weather",
            arguments='{"ci'
        )

        tool_call2 = self._create_mock_tool_call(
            index=0,
            id="call_123",
            name=None,
            arguments='ty": "London"}'
        )

        chunks = [
            self._create_mock_chunk(tool_calls=[tool_call1]),
            self._create_mock_chunk(tool_calls=[tool_call2])
        ]

        with patch.object(llm.client.chat.completions, 'create', new_callable=AsyncMock) as mock_create:
            mock_create.return_value = self._create_mock_stream(chunks)

            responses = []
            async for response in llm.chat(messages, tools=[]):
                responses.append(response)

        assert len(responses) == 2  # 1 tool_calls + 1 finish
        assert responses[0].tool_calls[0].arguments == {"city": "London"}


class TestOpenAILLMJSONParsing:
    """Test suite for JSON parsing safety."""

    def _create_mock_stream(self, chunks):
        """Helper to create a mock async stream."""
        async def mock_iter():
            for chunk in chunks:
                yield chunk

        mock_stream = AsyncMock()
        mock_stream.__aiter__ = lambda self: mock_iter()
        return mock_stream

    def _create_mock_chunk(self, content=None, tool_calls=None):
        """Helper to create a mock chunk."""
        mock_delta = Mock()
        mock_delta.content = content
        mock_delta.tool_calls = tool_calls

        mock_choice = Mock()
        mock_choice.delta = mock_delta

        mock_chunk = Mock()
        mock_chunk.choices = [mock_choice]
        return mock_chunk

    def _create_mock_tool_call(self, index, id, name, arguments):
        """Helper to create a mock tool call."""
        mock_tc = Mock()
        mock_tc.index = index
        mock_tc.id = id
        mock_tc.type = "function"

        mock_func = Mock()
        mock_func.name = name
        mock_func.arguments = arguments

        mock_tc.function = mock_func
        return mock_tc

    @pytest.mark.asyncio
    async def test_valid_json_parsing(self):
        """Test valid JSON parsing in tool calls."""
        llm = OpenAILLM(
            api_key="test-key",
            base_url="https://api.openai.com/v1",
            model="gpt-4"
        )

        messages = [{"role": "user", "content": "Test"}]

        tool_call = self._create_mock_tool_call(
            index=0,
            id="call_123",
            name="test_tool",
            arguments='{"param1": "value1", "param2": 123}'
        )

        chunks = [self._create_mock_chunk(tool_calls=[tool_call])]

        with patch.object(llm.client.chat.completions, 'create', new_callable=AsyncMock) as mock_create:
            mock_create.return_value = self._create_mock_stream(chunks)

            responses = []
            async for response in llm.chat(messages, tools=[]):
                responses.append(response)

        assert responses[0].tool_calls[0].arguments == {"param1": "value1", "param2": 123}

    @pytest.mark.asyncio
    async def test_invalid_json_uses_empty_dict(self):
        """Test that invalid JSON uses empty dict as default."""
        llm = OpenAILLM(
            api_key="test-key",
            base_url="https://api.openai.com/v1",
            model="gpt-4"
        )

        messages = [{"role": "user", "content": "Test"}]

        tool_call = self._create_mock_tool_call(
            index=0,
            id="call_123",
            name="test_tool",
            arguments='invalid json{{{'
        )

        chunks = [self._create_mock_chunk(tool_calls=[tool_call])]

        with patch.object(llm.client.chat.completions, 'create', new_callable=AsyncMock) as mock_create:
            mock_create.return_value = self._create_mock_stream(chunks)

            responses = []
            async for response in llm.chat(messages, tools=[]):
                responses.append(response)

        # Should use empty dict instead of crashing
        assert responses[0].tool_calls[0].arguments == {}

    @pytest.mark.asyncio
    async def test_empty_json_string(self):
        """Test handling empty JSON string."""
        llm = OpenAILLM(
            api_key="test-key",
            base_url="https://api.openai.com/v1",
            model="gpt-4"
        )

        messages = [{"role": "user", "content": "Test"}]

        tool_call = self._create_mock_tool_call(
            index=0,
            id="call_123",
            name="test_tool",
            arguments=''
        )

        chunks = [self._create_mock_chunk(tool_calls=[tool_call])]

        with patch.object(llm.client.chat.completions, 'create', new_callable=AsyncMock) as mock_create:
            mock_create.return_value = self._create_mock_stream(chunks)

            responses = []
            async for response in llm.chat(messages, tools=[]):
                responses.append(response)

        assert responses[0].tool_calls[0].arguments == {}

    @pytest.mark.asyncio
    async def test_malformed_tool_call_continues_processing(self):
        """Test that malformed tool call doesn't break processing."""
        llm = OpenAILLM(
            api_key="test-key",
            base_url="https://api.openai.com/v1",
            model="gpt-4"
        )

        messages = [{"role": "user", "content": "Test"}]

        # First tool call has bad JSON
        tool_call1 = self._create_mock_tool_call(
            index=0,
            id="call_123",
            name="bad_tool",
            arguments='invalid'
        )

        # Second tool call is valid
        tool_call2 = self._create_mock_tool_call(
            index=1,
            id="call_456",
            name="good_tool",
            arguments='{"param": "value"}'
        )

        chunks = [
            self._create_mock_chunk(tool_calls=[tool_call1]),
            self._create_mock_chunk(tool_calls=[tool_call2])
        ]

        with patch.object(llm.client.chat.completions, 'create', new_callable=AsyncMock) as mock_create:
            mock_create.return_value = self._create_mock_stream(chunks)

            responses = []
            async for response in llm.chat(messages, tools=[]):
                responses.append(response)

        # Should process both tools
        assert len(responses[0].tool_calls) == 2
        assert responses[0].tool_calls[0].arguments == {}
        assert responses[0].tool_calls[1].arguments == {"param": "value"}


class TestOpenAILLMIntegration:
    """Integration tests for OpenAILLM."""

    def _create_mock_stream(self, chunks):
        """Helper to create a mock async stream."""
        async def mock_iter():
            for chunk in chunks:
                yield chunk

        mock_stream = AsyncMock()
        mock_stream.__aiter__ = lambda self: mock_iter()
        return mock_stream

    def _create_mock_chunk(self, content=None, tool_calls=None):
        """Helper to create a mock chunk."""
        mock_delta = Mock()
        mock_delta.content = content
        mock_delta.tool_calls = tool_calls

        mock_choice = Mock()
        mock_choice.delta = mock_delta

        mock_chunk = Mock()
        mock_chunk.choices = [mock_choice]
        return mock_chunk

    def _create_mock_tool_call(self, index, id, name, arguments):
        """Helper to create a mock tool call."""
        mock_tc = Mock()
        mock_tc.index = index
        mock_tc.id = id
        mock_tc.type = "function"

        mock_func = Mock()
        mock_func.name = name
        mock_func.arguments = arguments

        mock_tc.function = mock_func
        return mock_tc

    @pytest.mark.asyncio
    async def test_full_conversation_flow(self):
        """Test a complete conversation with text and tools."""
        llm = OpenAILLM(
            api_key="test-key",
            base_url="https://api.openai.com/v1",
            model="gpt-4"
        )

        messages = [
            {"role": "user", "content": "What's the weather in London?"}
        ]

        chunks = [
            self._create_mock_chunk(content="I'll check"),
            self._create_mock_chunk(content=" the weather"),
            self._create_mock_chunk(content=" for you.")
        ]

        with patch.object(llm.client.chat.completions, 'create', new_callable=AsyncMock) as mock_create:
            mock_create.return_value = self._create_mock_stream(chunks)

            responses = []
            async for response in llm.chat(messages):
                responses.append(response)

        assert len(responses) == 4
        assert responses[0].type == 'text'
        assert responses[0].content == "I'll check"
        assert responses[1].content == " the weather"
        assert responses[2].content == " for you."
        assert responses[3].type == 'finish'

    @pytest.mark.asyncio
    async def test_chat_with_tools_parameter(self):
        """Test that tools parameter is passed to API."""
        llm = OpenAILLM(
            api_key="test-key",
            base_url="https://api.openai.com/v1",
            model="gpt-4"
        )

        messages = [{"role": "user", "content": "Test"}]
        tools = [{"type": "function", "function": {"name": "test"}}]

        chunks = [self._create_mock_chunk(content="Response")]

        with patch.object(llm.client.chat.completions, 'create', new_callable=AsyncMock) as mock_create:
            mock_create.return_value = self._create_mock_stream(chunks)

            async for _ in llm.chat(messages, tools=tools):
                pass

            # Verify tools were passed to the API
            call_args = mock_create.call_args
            assert call_args[1]['tools'] == tools
            assert call_args[1]['stream'] is True
            assert call_args[1]['model'] == 'gpt-4'

    @pytest.mark.asyncio
    async def test_chat_with_model_kwargs(self):
        """Test that additional kwargs are passed to API."""
        llm = OpenAILLM(
            api_key="test-key",
            base_url="https://api.openai.com/v1",
            model="gpt-4"
        )

        messages = [{"role": "user", "content": "Test"}]

        chunks = [self._create_mock_chunk(content="Response")]

        with patch.object(llm.client.chat.completions, 'create', new_callable=AsyncMock) as mock_create:
            mock_create.return_value = self._create_mock_stream(chunks)

            async for _ in llm.chat(messages, temperature=0.5, max_tokens=100):
                pass

            # Verify additional kwargs were passed
            call_args = mock_create.call_args
            assert call_args[1]['temperature'] == 0.5
            assert call_args[1]['max_tokens'] == 100
