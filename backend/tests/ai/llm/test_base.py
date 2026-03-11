"""Unit tests for BaseLLM abstract class."""

import pytest
from unittest.mock import AsyncMock
from app.ai.llm.base import BaseLLM
from app.ai.schema import AgentResponse


class MockLLM(BaseLLM):
    """Mock implementation of BaseLLM for testing."""

    async def chat(self, messages, tools=None, **kwargs):
        """Mock chat implementation."""
        for msg in messages:
            yield AgentResponse(
                type='text',
                content=f"Response to: {msg.get('content', '')}"
            )
        yield AgentResponse(type='finish')


class TestBaseLLM:
    """Test suite for BaseLLM abstract class."""

    def test_base_llm_is_abstract(self):
        """Test that BaseLLM cannot be instantiated directly."""
        with pytest.raises(TypeError):
            BaseLLM()

    def test_mock_llm_instantiation(self):
        """Test that concrete implementation can be instantiated."""
        llm = MockLLM()
        assert llm is not None
        assert isinstance(llm, BaseLLM)

    @pytest.mark.asyncio
    async def test_chat_returns_async_generator(self):
        """Test that chat returns an async generator."""
        llm = MockLLM()
        messages = [{"role": "user", "content": "Hello"}]

        result = llm.chat(messages)
        assert hasattr(result, '__aiter__')
        assert hasattr(result, '__anext__')

    @pytest.mark.asyncio
    async def test_chat_yields_agent_responses(self):
        """Test that chat yields AgentResponse objects."""
        llm = MockLLM()
        messages = [
            {"role": "user", "content": "Hello"},
            {"role": "user", "content": "How are you?"}
        ]

        responses = []
        async for response in llm.chat(messages):
            responses.append(response)
            assert isinstance(response, AgentResponse)

        assert len(responses) == 3  # 2 text + 1 finish

    @pytest.mark.asyncio
    async def test_chat_with_tools_parameter(self):
        """Test that chat accepts tools parameter."""
        llm = MockLLM()
        messages = [{"role": "user", "content": "Hello"}]
        tools = [{"type": "function", "function": {"name": "test"}}]

        responses = []
        async for response in llm.chat(messages, tools=tools):
            responses.append(response)

        assert len(responses) == 2  # 1 text + 1 finish

    @pytest.mark.asyncio
    async def test_chat_with_additional_kwargs(self):
        """Test that chat accepts additional kwargs."""
        llm = MockLLM()
        messages = [{"role": "user", "content": "Hello"}]

        responses = []
        async for response in llm.chat(
            messages,
            temperature=0.7,
            max_tokens=1000,
            top_p=0.9
        ):
            responses.append(response)

        assert len(responses) == 2  # 1 text + 1 finish

    @pytest.mark.asyncio
    async def test_chat_empty_messages(self):
        """Test chat behavior with empty messages list."""
        llm = MockLLM()
        messages = []

        responses = []
        async for response in llm.chat(messages):
            responses.append(response)

        assert len(responses) == 1  # Only finish
        assert responses[0].type == 'finish'

    @pytest.mark.asyncio
    async def test_chat_multiple_yields(self):
        """Test that chat can yield multiple responses."""
        llm = MockLLM()
        messages = [
            {"role": "user", "content": "First"},
            {"role": "user", "content": "Second"},
            {"role": "user", "content": "Third"}
        ]

        responses = []
        async for response in llm.chat(messages):
            responses.append(response)

        assert len(responses) == 4  # 3 text + 1 finish
        assert responses[0].type == 'text'
        assert responses[1].type == 'text'
        assert responses[2].type == 'text'
        assert responses[3].type == 'finish'

    @pytest.mark.asyncio
    async def test_concrete_implementation_required(self):
        """Test that concrete classes must implement chat method."""
        class IncompleteLLM(BaseLLM):
            pass

        llm = IncompleteLLM()

        with pytest.raises(TypeError):
            # Attempting to call unimplemented chat method
            await llm.chat([]).__anext__()

    def test_base_llm_interface_definition(self):
        """Test that BaseLLM defines the correct interface."""
        assert hasattr(BaseLLM, 'chat')
        assert callable(BaseLLM.chat)

    def test_chat_method_signature(self):
        """Test that chat method has the correct signature."""
        import inspect
        sig = inspect.signature(BaseLLM.chat)
        params = list(sig.parameters.keys())

        assert 'messages' in params
        assert 'tools' in params
        assert 'kwargs' in params

    @pytest.mark.asyncio
    async def test_chat_generator_exhaustion(self):
        """Test that the generator can be fully exhausted."""
        llm = MockLLM()
        messages = [{"role": "user", "content": "Test"}]

        responses = []
        async for response in llm.chat(messages):
            responses.append(response)

        # Verify we can't get more after exhaustion
        assert len(responses) == 2  # 1 text + 1 finish

    @pytest.mark.asyncio
    async def test_chat_with_none_tools(self):
        """Test chat with None as tools parameter."""
        llm = MockLLM()
        messages = [{"role": "user", "content": "Hello"}]

        responses = []
        async for response in llm.chat(messages, tools=None):
            responses.append(response)

        assert len(responses) == 2  # 1 text + 1 finish
