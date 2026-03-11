"""单元测试：BaseAgent 抽象类

测试 BaseAgent 的：
1. 初始化逻辑
2. 工具和技能管理
3. 系统提示词生成
4. 对话功能
5. 属性访问
6. 错误处理
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, Mock, patch
from typing import Any

from app.ai.agents.base import BaseAgent
from app.ai.context.base import Context
from app.ai.llm.base import BaseLLM
from app.ai.schema import AgentResponse, AgentRequest


class ConcreteAgent(BaseAgent):
    """用于测试的具体 Agent 实现"""

    @property
    def name(self) -> str:
        return "test_agent"

    @property
    def description(self) -> str:
        return "A test agent"

    @property
    def system_prompt(self) -> str:
        return "You are a test agent."


class TestBaseAgentInit:
    """测试 BaseAgent 初始化"""

    def test_init_with_tools_only(self):
        """测试仅使用工具列表初始化"""
        agent = ConcreteAgent(tool_names=["weather", "web_search"])

        assert agent.skill_set is not None
        assert agent.tool_names == ["weather", "web_search"]
        assert agent.skill_names == []

    def test_init_with_tools_and_skills(self):
        """测试使用工具和技能列表初始化"""
        agent = ConcreteAgent(
            tool_names=["weather", "web_search"],
            skill_names=["test_skill"]
        )

        assert agent.skill_set is not None
        assert agent.tool_names == ["weather", "web_search"]
        assert agent.skill_names == ["test_skill"]

    def test_init_with_empty_tool_list(self):
        """测试使用空工具列表初始化"""
        agent = ConcreteAgent(tool_names=[])

        assert agent.tool_names == []

    def test_init_with_none_skills(self):
        """测试技能参数为 None 时使用默认值"""
        agent = ConcreteAgent(
            tool_names=["weather"],
            skill_names=None
        )

        assert agent.skill_set is not None
        assert agent.skill_names == []

    @patch('app.ai.agents.base.skill_set_factory')
    def test_skill_set_factory_called(self, mock_factory):
        """测试技能集工厂被正确调用"""
        mock_skill_set = MagicMock()
        mock_skill_set.skill_names = ["test_skill"]
        mock_skill_set.skills = []
        mock_skill_set.to_xml_summary = Mock(return_value="<skills></skills>")
        mock_factory.create = Mock(return_value=mock_skill_set)

        agent = ConcreteAgent(
            tool_names=["weather"],
            skill_names=["test_skill"]
        )

        mock_factory.create.assert_called_once_with(["test_skill"])
        assert agent.skill_set == mock_skill_set


class TestBaseAgentProperties:
    """测试 BaseAgent 属性"""

    def test_name_property(self):
        """测试 name 属性"""
        agent = ConcreteAgent(tool_names=[])
        assert agent.name == "test_agent"

    def test_description_property(self):
        """测试 description 属性"""
        agent = ConcreteAgent(tool_names=[])
        assert agent.description == "A test agent"

    def test_system_prompt_property(self):
        """测试 system_prompt 属性"""
        agent = ConcreteAgent(tool_names=[])
        assert agent.system_prompt == "You are a test agent."

    def test_tool_names_property(self):
        """测试 tool_names 属性"""
        agent = ConcreteAgent(tool_names=["weather", "web_search"])
        assert agent.tool_names == ["weather", "web_search"]

    def test_skill_names_property(self):
        """测试 skill_names 属性"""
        agent = ConcreteAgent(
            tool_names=[],
            skill_names=["skill1", "skill2"]
        )
        assert agent.skill_names == ["skill1", "skill2"]

    def test_skills_property(self):
        """测试 skills 属性"""
        mock_skill_set = MagicMock()
        mock_skills = [MagicMock(), MagicMock()]
        mock_skill_set.skills = mock_skills

        with patch('app.ai.agents.base.skill_set_factory') as mock_factory:
            mock_factory.create = Mock(return_value=mock_skill_set)
            agent = ConcreteAgent(tool_names=[], skill_names=["skill1"])
            assert agent.skills == mock_skills

    def test_info_property(self):
        """测试 info 属性返回完整的 agent 信息"""
        agent = ConcreteAgent(
            tool_names=["weather"],
            skill_names=["test_skill"]
        )

        info = agent.info

        assert info["name"] == "test_agent"
        assert info["description"] == "A test agent"
        assert info["system_prompt"] == "You are a test agent."
        assert info["tool_names"] == ["weather"]
        assert info["skill_names"] == ["test_skill"]


class TestBaseAgentToolDefinitions:
    """测试工具定义相关功能"""

    @patch('app.ai.agents.base.tool_registry')
    def test_tool_definitions_with_valid_tools(self, mock_registry):
        """测试获取有效的工具定义"""
        mock_registry.get_tool_definitions = Mock(return_value=[
            {"name": "weather", "description": "Get weather"},
            {"name": "web_search", "description": "Search web"}
        ])

        agent = ConcreteAgent(tool_names=["weather", "web_search"])

        tool_defs = agent.tool_definitions
        assert len(tool_defs) == 2
        assert tool_defs[0]["name"] == "weather"
        assert tool_defs[1]["name"] == "web_search"

    @patch('app.ai.agents.base.tool_registry')
    def test_tool_definitions_with_empty_tools(self, mock_registry):
        """测试工具列表为空时返回空列表"""
        mock_registry.get_tool_definitions = Mock(return_value=[])

        agent = ConcreteAgent(tool_names=[])

        tool_defs = agent.tool_definitions
        assert tool_defs == []


class TestBaseAgentChat:
    """测试对话功能"""

    @pytest.mark.asyncio
    async def test_chat_with_basic_messages(self):
        """测试基本对话功能"""
        # 创建 mock 对象
        mock_llm = AsyncMock(spec=BaseLLM)
        mock_response = AgentResponse(
            role="assistant",
            content="Hello! How can I help you?"
        )

        # 模拟流式响应
        async def mock_stream():
            yield mock_response

        mock_llm.chat = Mock(return_value=mock_stream())

        # 创建上下文
        messages = [
            AgentRequest(role="user", content="Hello")
        ]
        context = Context(messages=messages)

        # 执行对话
        agent = ConcreteAgent(tool_names=[])
        responses = []
        async for response in agent.chat(context, mock_llm):
            responses.append(response)

        assert len(responses) == 1
        assert responses[0].content == "Hello! How can I help you?"

    @pytest.mark.asyncio
    async def test_chat_with_skills_in_system_prompt(self):
        """测试系统提示词包含技能信息"""
        mock_llm = AsyncMock(spec=BaseLLM)

        mock_skill_set = MagicMock()
        mock_skill_set.skill_names = ["test_skill"]
        mock_skill_set.to_xml_summary = Mock(return_value="<skill>Test Skill</skill>")

        with patch('app.ai.agents.base.skill_set_factory') as mock_factory:
            mock_factory.create = Mock(return_value=mock_skill_set)

            async def mock_stream():
                yield AgentResponse(role="assistant", content="Response")

            mock_llm.chat = Mock(return_value=mock_stream())

            messages = [AgentRequest(role="user", content="Test")]
            context = Context(messages=messages)

            agent = ConcreteAgent(tool_names=[], skill_names=["test_skill"])
            responses = []
            async for response in agent.chat(context, mock_llm):
                responses.append(response)

            # 验证 llm.chat 被调用，且系统提示词包含技能信息
            mock_llm.chat.assert_called_once()
            call_args = mock_llm.chat.call_args
            messages_arg = call_args[0][0]

            assert messages_arg[0]["role"] == "system"
            assert "Available Skills" in messages_arg[0]["content"]
            assert "<skill>Test Skill</skill>" in messages_arg[0]["content"]

    @pytest.mark.asyncio
    async def test_chat_with_empty_skill_xml_summary(self):
        """测试技能 XML 摘要为空时不添加技能部分"""
        mock_llm = AsyncMock(spec=BaseLLM)
        mock_skill_set = MagicMock()
        mock_skill_set.skill_names = ["test_skill"]
        mock_skill_set.to_xml_summary = Mock(return_value="")

        with patch('app.ai.agents.base.skill_set_factory') as mock_factory:
            mock_factory.create = Mock(return_value=mock_skill_set)

            async def mock_stream():
                yield AgentResponse(role="assistant", content="Response")

            mock_llm.chat = Mock(return_value=mock_stream())

            messages = [AgentRequest(role="user", content="Test")]
            context = Context(messages=messages)

            agent = ConcreteAgent(tool_names=[], skill_names=["test_skill"])
            responses = []
            async for response in agent.chat(context, mock_llm):
                responses.append(response)

            # 验证系统提示词不包含技能部分
            call_args = mock_llm.chat.call_args
            messages_arg = call_args[0][0]
            system_prompt = messages_arg[0]["content"]

            assert "Available Skills" not in system_prompt

    @patch('app.ai.agents.base.tool_registry')
    @pytest.mark.asyncio
    async def test_chat_passes_tool_definitions(self, mock_registry):
        """测试工具定义被正确传递给 LLM"""
        mock_llm = AsyncMock(spec=BaseLLM)
        mock_registry.get_tool_definitions = Mock(return_value=[
            {"name": "weather", "description": "Get weather"}
        ])

        async def mock_stream():
            yield AgentResponse(role="assistant", content="Response")

        mock_llm.chat = Mock(return_value=mock_stream())

        messages = [AgentRequest(role="user", content="Test")]
        context = Context(messages=messages)

        agent = ConcreteAgent(tool_names=["weather"])

        responses = []
        async for response in agent.chat(context, mock_llm):
            responses.append(response)

        # 验证工具定义被传递
        call_args = mock_llm.chat.call_args
        tool_defs_arg = call_args[0][1]
        assert len(tool_defs_arg) == 1
        assert tool_defs_arg[0]["name"] == "weather"

    @patch('app.ai.agents.base.tool_registry')
    @pytest.mark.asyncio
    async def test_chat_with_empty_tool_definitions(self, mock_registry):
        """测试工具定义为空列表时传递空列表"""
        mock_llm = AsyncMock(spec=BaseLLM)
        mock_registry.get_tool_definitions = Mock(return_value=[])

        async def mock_stream():
            yield AgentResponse(role="assistant", content="Response")

        mock_llm.chat = Mock(return_value=mock_stream())

        messages = [AgentRequest(role="user", content="Test")]
        context = Context(messages=messages)

        agent = ConcreteAgent(tool_names=[])

        responses = []
        async for response in agent.chat(context, mock_llm):
            responses.append(response)

        # 验证传递空列表
        call_args = mock_llm.chat.call_args
        tool_defs_arg = call_args[0][1]
        assert tool_defs_arg == []

    @pytest.mark.asyncio
    async def test_chat_with_invalid_context_messages(self):
        """测试无效的上下文消息抛出异常"""
        mock_llm = AsyncMock(spec=BaseLLM)

        # 测试 None 消息列表
        agent = ConcreteAgent(tool_names=[])

        # 创建返回空列表的上下文
        context = MagicMock()
        context.get_openai_messages = Mock(return_value=None)

        with pytest.raises(ValueError, match="Context messages 必须是非空列表"):
            async for _ in agent.chat(context, mock_llm):
                pass

    @pytest.mark.asyncio
    async def test_chat_with_non_list_context_messages(self):
        """测试非列表的上下文消息抛出异常"""
        mock_llm = AsyncMock(spec=BaseLLM)
        agent = ConcreteAgent(tool_names=[])

        # 创建返回非列表的上下文
        context = MagicMock()
        context.get_openai_messages = Mock(return_value="not a list")

        with pytest.raises(ValueError, match="Context messages 必须是非空列表"):
            async for _ in agent.chat(context, mock_llm):
                pass

    @pytest.mark.asyncio
    async def test_chat_passes_kwargs_to_llm(self):
        """测试额外的 kwargs 被传递给 LLM"""
        mock_llm = AsyncMock(spec=BaseLLM)

        async def mock_stream():
            yield AgentResponse(role="assistant", content="Response")

        mock_llm.chat = Mock(return_value=mock_stream())

        messages = [AgentRequest(role="user", content="Test")]
        context = Context(messages=messages)

        agent = ConcreteAgent(tool_names=[])

        responses = []
        async for response in agent.chat(context, mock_llm, temperature=0.7, max_tokens=1000):
            responses.append(response)

        # 验证 kwargs 被传递
        call_kwargs = mock_llm.chat.call_args[1]
        assert call_kwargs["temperature"] == 0.7
        assert call_kwargs["max_tokens"] == 1000

    @pytest.mark.asyncio
    async def test_chat_with_multiple_responses(self):
        """测试流式对话返回多个响应"""
        mock_llm = AsyncMock(spec=BaseLLM)

        async def mock_stream():
            yield AgentResponse(role="assistant", content="Hello")
            yield AgentResponse(role="assistant", content=" world")

        mock_llm.chat = Mock(return_value=mock_stream())

        messages = [AgentRequest(role="user", content="Test")]
        context = Context(messages=messages)

        agent = ConcreteAgent(tool_names=[])

        responses = []
        async for response in agent.chat(context, mock_llm):
            responses.append(response)

        assert len(responses) == 2
        assert responses[0].content == "Hello"
        assert responses[1].content == " world"


class TestBaseAgentAbstractMethods:
    """测试抽象方法"""

    def test_base_agent_cannot_be_instantiated(self):
        """测试 BaseAgent 不能被直接实例化"""
        with pytest.raises(TypeError):
            BaseAgent(tool_names=[])

    def test_concrete_agent_implements_all_abstract_methods(self):
        """测试具体 Agent 实现了所有抽象方法"""
        agent = ConcreteAgent(tool_names=[])

        # 所有抽象属性都应该可访问
        assert agent.name is not None
        assert agent.description is not None
        assert agent.system_prompt is not None
