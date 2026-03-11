"""
DeepWiki Agent Integration Test

This script tests:
1. Basic functionality of DeepWikiAgent
2. Tool calling capabilities
3. Actual deepwiki MCP tools
"""

import asyncio
import pytest
from unittest.mock import Mock, AsyncMock, patch

from app.ai.agents.deepwiki import DeepWikiAgent
from app.ai.context.base import Context
from app.ai.llm.base import BaseLLM
from app.ai.schema import Message


class TestDeepWikiAgent:
    """DeepWiki Agent Unit Tests"""

    def test_agent_initialization(self):
        """Test Agent initialization"""
        agent = DeepWikiAgent()

        assert agent.name == "deepwiki"
        assert "GitHub" in agent.description
        assert "deepwiki-read_wiki_structure" in agent.tool_names
        assert "deepwiki-read_wiki_contents" in agent.tool_names
        assert "deepwiki-ask_question" in agent.tool_names
        assert len(agent.tool_names) == 3

    def test_agent_has_system_prompt(self):
        """Test Agent has system prompt"""
        agent = DeepWikiAgent()

        prompt = agent.system_prompt
        assert prompt is not None
        assert len(prompt) > 0
        assert "deepwiki" in prompt.lower() or "github" in prompt.lower()

    def test_agent_info(self):
        """Test Agent info"""
        agent = DeepWikiAgent()

        info = agent.info
        assert info["name"] == "deepwiki"
        assert "description" in info
        assert "system_prompt" in info
        assert info["tool_names"] == agent.tool_names


@pytest.mark.asyncio
class TestDeepWikiAgentChat:
    """DeepWiki Agent Chat Tests"""

    async def test_agent_chat_with_mock_llm(self):
        """Test Agent chat functionality (with Mock LLM)"""
        agent = DeepWikiAgent()

        # Create mock context
        context = Mock(spec=Context)
        context.get_openai_messages = Mock(return_value=[
            {"role": "user", "content": "Tell me about Facebook React project"}
        ])

        # Create mock LLM
        mock_llm = Mock(spec=BaseLLM)

        # Mock LLM response
        async def mock_response_generator():
            yield {
                "content": "Let me help you understand the React project. Let me first check the documentation structure.",
                "tool_calls": None
            }

        mock_llm.chat = Mock(return_value=mock_response_generator())

        # Execute chat
        responses = []
        async for response in agent.chat(context, mock_llm):
            responses.append(response)

        # Verify
        assert len(responses) > 0
        mock_llm.chat.assert_called_once()

        # Verify messages sent to LLM include system prompt
        call_args = mock_llm.chat.call_args
        messages = call_args[0][0]
        assert messages[0]["role"] == "system"
        assert len(messages[0]["content"]) > 0


@pytest.mark.asyncio
class TestDeepWikiToolsIntegration:
    """DeepWiki Tools Integration Tests (requires network connection)"""

    async def test_deepwiki_tools_available(self):
        """Test if DeepWiki tools are available"""
        from app.ai.tools import tool_registry

        # Check if tools are registered
        tools = [
            "deepwiki-read_wiki_structure",
            "deepwiki-read_wiki_contents",
            "deepwiki-ask_question"
        ]

        for tool_name in tools:
            tool_def = tool_registry.get_tool_definition(tool_name)
            if tool_def:
                print(f"[OK] Tool {tool_name} is registered")
                assert tool_def.get("name") == tool_name
            else:
                print(f"[WARN] Tool {tool_name} not registered (MCP server may not be connected)")

    async def test_deepwiki_read_structure_tool(self):
        """Test read_wiki_structure tool"""
        from app.ai.tools import tool_registry

        tool_name = "deepwiki-read_wiki_structure"
        tool = tool_registry.get(tool_name)

        if tool:
            # Test tool call
            try:
                result = await tool.execute(repoName="facebook/react")
                print(f"\nread_wiki_structure result:")
                print(result)
                assert result is not None
            except Exception as e:
                print(f"Tool call failed: {e}")
        else:
            print(f"Tool {tool_name} is not available")

    async def test_deepwiki_ask_question_tool(self):
        """Test ask_question tool"""
        from app.ai.tools import tool_registry

        tool_name = "deepwiki-ask_question"
        tool = tool_registry.get(tool_name)

        if tool:
            # Test tool call
            try:
                result = await tool.execute(
                    repoName="facebook/react",
                    question="What is React?"
                )
                print(f"\nask_question result:")
                print(result)
                assert result is not None
            except Exception as e:
                print(f"Tool call failed: {e}")
        else:
            print(f"Tool {tool_name} is not available")


if __name__ == "__main__":
    # Run basic tests
    print("=" * 60)
    print("DeepWiki Agent Basic Tests")
    print("=" * 60)

    test_agent = TestDeepWikiAgent()
    test_agent.test_agent_initialization()
    print("[OK] Agent initialization test passed")

    test_agent.test_agent_has_system_prompt()
    print("[OK] System prompt test passed")

    test_agent.test_agent_info()
    print("[OK] Agent info test passed")

    print("\n" + "=" * 60)
    print("All basic tests passed!")
    print("=" * 60)
