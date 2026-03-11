"""单元测试：ChatAgent

测试 ChatAgent 的：
1. 初始化逻辑
2. 属性访问（name, description, system_prompt）
3. 工具配置
4. 系统提示词获取
5. 错误处理
"""

import pytest
from unittest.mock import Mock, patch, MagicMock

from app.ai.agents.chat import ChatAgent


class TestChatAgentInit:
    """测试 ChatAgent 初始化"""

    def test_init_creates_expected_tools(self):
        """测试初始化创建预期的工具"""
        agent = ChatAgent()

        # 验证工具名称正确
        assert agent.tool_names == ["weather", "web_search", "web_fetch", "load_skill"]

    def test_tool_names_property(self):
        """测试工具名称属性"""
        agent = ChatAgent()

        assert agent.tool_names == ["weather", "web_search", "web_fetch", "load_skill"]


class TestChatAgentProperties:
    """测试 ChatAgent 属性"""

    def test_name_property(self):
        """测试 name 属性返回正确值"""
        agent = ChatAgent()
        assert agent.name == "chat"

    def test_description_property(self):
        """测试 description 属性返回正确值"""
        agent = ChatAgent()
        expected = "一个简单的对话 Agent，可以回答简单问题并在互联网上搜索信息。"
        assert agent.description == expected

    @patch('app.ai.agents.chat.get_prompt')
    def test_system_prompt_property_success(self, mock_get_prompt):
        """测试成功获取系统提示词"""
        mock_get_prompt.return_value = "You are a helpful chat agent."

        agent = ChatAgent()
        prompt = agent.system_prompt

        assert prompt == "You are a helpful chat agent."
        mock_get_prompt.assert_called_once_with("builtin", "chat")

    @patch('app.ai.agents.chat.get_prompt')
    def test_system_prompt_property_not_found(self, mock_get_prompt):
        """测试系统提示词未找到时抛出 ValueError"""
        mock_get_prompt.return_value = None

        agent = ChatAgent()

        with pytest.raises(ValueError, match="Chat agent 的系统提示词未找到"):
            _ = agent.system_prompt

    @patch('app.ai.agents.chat.get_prompt')
    def test_system_prompt_property_exception_handling(self, mock_get_prompt):
        """测试获取系统提示词时的异常处理"""
        mock_get_prompt.side_effect = Exception("Prompt repository error")

        agent = ChatAgent()

        with pytest.raises(ValueError, match="获取 Chat agent 系统提示词失败"):
            _ = agent.system_prompt

        # 验证原始异常被链接
        try:
            _ = agent.system_prompt
        except ValueError as e:
            assert e.__cause__ is not None
            assert isinstance(e.__cause__, Exception)


class TestChatAgentInfo:
    """测试 ChatAgent 信息"""

    def test_info_property_contains_all_fields(self):
        """测试 info 属性包含所有字段"""
        with patch('app.ai.agents.chat.get_prompt') as mock_get_prompt:
            mock_get_prompt.return_value = "Test prompt"

            with patch('app.ai.agents.base.tool_set_factory') as mock_factory:
                mock_tool_set = MagicMock()
                mock_tool_set.tool_names = ["weather", "web_search", "web_fetch", "load_skill"]
                mock_tool_set.tool_definitions = []
                mock_factory.create = Mock(return_value=mock_tool_set)

                agent = ChatAgent()
                info = agent.info

                assert "name" in info
                assert "description" in info
                assert "system_prompt" in info
                assert "tool_names" in info
                assert "skill_names" in info

    def test_info_property_values(self):
        """测试 info 属性的值正确"""
        with patch('app.ai.agents.chat.get_prompt') as mock_get_prompt:
            mock_get_prompt.return_value = "Test prompt"

            agent = ChatAgent()
            info = agent.info

            assert info["name"] == "chat"
            assert info["description"] == "一个简单的对话 Agent，可以回答简单问题并在互联网上搜索信息。"
            assert info["system_prompt"] == "Test prompt"
            assert info["tool_names"] == ["weather", "web_search", "web_fetch", "load_skill"]
            assert info["skill_names"] == []


class TestChatAgentInheritance:
    """测试 ChatAgent 继承"""

    def test_is_instance_of_base_agent(self):
        """测试 ChatAgent 是 BaseAgent 的实例"""
        from app.ai.agents.base import BaseAgent

        agent = ChatAgent()
        assert isinstance(agent, BaseAgent)

    def test_implements_abstract_properties(self):
        """测试实现了所有抽象属性"""
        agent = ChatAgent()

        # 所有抽象属性都应该可访问
        assert agent.name is not None
        assert agent.description is not None
        assert agent.system_prompt is not None


class TestChatAgentToolConfiguration:
    """测试 ChatAgent 工具配置"""

    def test_has_weather_tool(self):
        """测试包含天气工具"""
        with patch('app.ai.agents.base.tool_set_factory') as mock_factory:
            mock_tool_set = MagicMock()
            mock_tool_set.tool_names = ["weather", "web_search", "web_fetch", "load_skill"]
            mock_factory.create = Mock(return_value=mock_tool_set)

            agent = ChatAgent()
            assert "weather" in agent.tool_names

    def test_has_web_search_tool(self):
        """测试包含网页搜索工具"""
        with patch('app.ai.agents.base.tool_set_factory') as mock_factory:
            mock_tool_set = MagicMock()
            mock_tool_set.tool_names = ["weather", "web_search", "web_fetch", "load_skill"]
            mock_factory.create = Mock(return_value=mock_tool_set)

            agent = ChatAgent()
            assert "web_search" in agent.tool_names

    def test_has_web_fetch_tool(self):
        """测试包含网页获取工具"""
        with patch('app.ai.agents.base.tool_set_factory') as mock_factory:
            mock_tool_set = MagicMock()
            mock_tool_set.tool_names = ["weather", "web_search", "web_fetch", "load_skill"]
            mock_factory.create = Mock(return_value=mock_tool_set)

            agent = ChatAgent()
            assert "web_fetch" in agent.tool_names

    def test_has_load_skill_tool(self):
        """测试包含技能加载工具"""
        with patch('app.ai.agents.base.tool_set_factory') as mock_factory:
            mock_tool_set = MagicMock()
            mock_tool_set.tool_names = ["weather", "web_search", "web_fetch", "load_skill"]
            mock_factory.create = Mock(return_value=mock_tool_set)

            agent = ChatAgent()
            assert "load_skill" in agent.tool_names

    def test_tool_count(self):
        """测试工具数量正确"""
        with patch('app.ai.agents.base.tool_set_factory') as mock_factory:
            mock_tool_set = MagicMock()
            mock_tool_set.tool_names = ["weather", "web_search", "web_fetch", "load_skill"]
            mock_factory.create = Mock(return_value=mock_tool_set)

            agent = ChatAgent()
            assert len(agent.tool_names) == 4


class TestChatAgentErrorHandling:
    """测试 ChatAgent 错误处理"""

    @patch('app.ai.agents.chat.get_prompt')
    def test_system_prompt_with_empty_string(self, mock_get_prompt):
        """测试系统提示词为空字符串时的处理"""
        mock_get_prompt.return_value = ""

        agent = ChatAgent()

        # 空字符串应该被接受（不是 None）
        with pytest.raises(ValueError, match="Chat agent 的系统提示词未找到"):
            _ = agent.system_prompt

    @patch('app.ai.agents.chat.get_prompt')
    def test_system_prompt_with_whitespace_string(self, mock_get_prompt):
        """测试系统提示词为空白字符串时的处理"""
        mock_get_prompt.return_value = "   "

        agent = ChatAgent()

        # 空白字符串应该被接受（不是 None）
        prompt = agent.system_prompt
        assert prompt == "   "

    @patch('app.ai.agents.chat.get_prompt')
    def test_system_prompt_preserves_content(self, mock_get_prompt):
        """测试系统提示词内容被保留"""
        expected_prompt = """
        You are a helpful assistant.
        You can search the web and get weather information.
        """
        mock_get_prompt.return_value = expected_prompt

        agent = ChatAgent()
        prompt = agent.system_prompt

        assert prompt == expected_prompt
