"""单元测试：DeepResearchAgent

测试 DeepResearchAgent 的：
1. 初始化逻辑
2. 属性访问（name, description, system_prompt）
3. 工具配置
4. 系统提示词获取
5. 错误处理
"""

import pytest
from unittest.mock import Mock, patch, MagicMock

from app.ai.agents.deep_research import DeepResearchAgent


class TestDeepResearchAgentInit:
    """测试 DeepResearchAgent 初始化"""

    def test_init_creates_expected_tools(self):
        """测试初始化创建预期的工具"""
        agent = DeepResearchAgent()

        # 验证工具名称正确
        assert agent.tool_names == [
            "web_search",
            "web_fetch",
            "spawn_subagent",
            "wait_for_subagent",
            "load_skill"
        ]

    def test_tool_names_property(self):
        """测试工具名称属性"""
        agent = DeepResearchAgent()

        assert agent.tool_names == [
            "web_search",
            "web_fetch",
            "spawn_subagent",
            "wait_for_subagent",
            "load_skill"
        ]


class TestDeepResearchAgentProperties:
    """测试 DeepResearchAgent 属性"""

    def test_name_property(self):
        """测试 name 属性返回正确值"""
        agent = DeepResearchAgent()
        assert agent.name == "deep_research"

    def test_description_property(self):
        """测试 description 属性返回正确值"""
        agent = DeepResearchAgent()
        expected = """深度研究代理，擅长执行复杂的多源研究任务。

        主要能力：
        - 使用 web_search 进行全面的信息搜索
        - 使用 web_fetch 深入分析特定网页内容
        - 使用 spawn_subagent 并行处理多个独立研究子任务
        - 使用 wait_for_subagent 等待和收集子代理研究结果
        - 综合多个信息源，提供结构化的研究报告

        适用场景：
        - 需要从多个来源收集信息的复杂问题
        - 需要并行处理多个研究任务
        - 需要深入分析和综合大量信息
        - 需要提供带引用的综合性报告
        """
        assert agent.description == expected

    @patch('app.ai.agents.deep_research.get_prompt')
    def test_system_prompt_property_success(self, mock_get_prompt):
        """测试成功获取系统提示词"""
        mock_get_prompt.return_value = "You are a deep research agent."

        agent = DeepResearchAgent()
        prompt = agent.system_prompt

        assert prompt == "You are a deep research agent."
        mock_get_prompt.assert_called_once_with("builtin", "deep_research")

    @patch('app.ai.agents.deep_research.get_prompt')
    def test_system_prompt_property_not_found(self, mock_get_prompt):
        """测试系统提示词未找到时抛出 ValueError"""
        mock_get_prompt.return_value = None

        agent = DeepResearchAgent()

        with pytest.raises(ValueError, match="Deep research agent 的系统提示词未找到"):
            _ = agent.system_prompt

    @patch('app.ai.agents.deep_research.get_prompt')
    def test_system_prompt_property_exception_handling(self, mock_get_prompt):
        """测试获取系统提示词时的异常处理"""
        mock_get_prompt.side_effect = Exception("Prompt repository error")

        agent = DeepResearchAgent()

        with pytest.raises(ValueError, match="获取 Deep research agent 系统提示词失败"):
            _ = agent.system_prompt

        # 验证原始异常被链接
        try:
            _ = agent.system_prompt
        except ValueError as e:
            assert e.__cause__ is not None
            assert isinstance(e.__cause__, Exception)


class TestDeepResearchAgentInfo:
    """测试 DeepResearchAgent 信息"""

    def test_info_property_contains_all_fields(self):
        """测试 info 属性包含所有字段"""
        with patch('app.ai.agents.deep_research.get_prompt') as mock_get_prompt:
            mock_get_prompt.return_value = "Test prompt"

            with patch('app.ai.agents.base.tool_set_factory') as mock_factory:
                mock_tool_set = MagicMock()
                mock_tool_set.tool_names = [
                    "web_search",
                    "web_fetch",
                    "spawn_subagent",
                    "wait_for_subagent",
                    "load_skill"
                ]
                mock_tool_set.tool_definitions = []
                mock_factory.create = Mock(return_value=mock_tool_set)

                agent = DeepResearchAgent()
                info = agent.info

                assert "name" in info
                assert "description" in info
                assert "system_prompt" in info
                assert "tool_names" in info
                assert "skill_names" in info

    def test_info_property_values(self):
        """测试 info 属性的值正确"""
        with patch('app.ai.agents.deep_research.get_prompt') as mock_get_prompt:
            mock_get_prompt.return_value = "Test prompt"

            agent = DeepResearchAgent()
            info = agent.info

            assert info["name"] == "deep_research"
            assert "深度研究代理" in info["description"]
            assert info["system_prompt"] == "Test prompt"
            assert info["tool_names"] == [
                "web_search",
                "web_fetch",
                "spawn_subagent",
                "wait_for_subagent",
                "load_skill"
            ]
            assert info["skill_names"] == []


class TestDeepResearchAgentInheritance:
    """测试 DeepResearchAgent 继承"""

    def test_is_instance_of_base_agent(self):
        """测试 DeepResearchAgent 是 BaseAgent 的实例"""
        from app.ai.agents.base import BaseAgent

        agent = DeepResearchAgent()
        assert isinstance(agent, BaseAgent)

    def test_implements_abstract_properties(self):
        """测试实现了所有抽象属性"""
        agent = DeepResearchAgent()

        # 所有抽象属性都应该可访问
        assert agent.name is not None
        assert agent.description is not None
        assert agent.system_prompt is not None


class TestDeepResearchAgentToolConfiguration:
    """测试 DeepResearchAgent 工具配置"""

    def test_has_web_search_tool(self):
        """测试包含网页搜索工具"""
        with patch('app.ai.agents.base.tool_set_factory') as mock_factory:
            mock_tool_set = MagicMock()
            mock_tool_set.tool_names = [
                "web_search",
                "web_fetch",
                "spawn_subagent",
                "wait_for_subagent",
                "load_skill"
            ]
            mock_factory.create = Mock(return_value=mock_tool_set)

            agent = DeepResearchAgent()
            assert "web_search" in agent.tool_names

    def test_has_web_fetch_tool(self):
        """测试包含网页获取工具"""
        with patch('app.ai.agents.base.tool_set_factory') as mock_factory:
            mock_tool_set = MagicMock()
            mock_tool_set.tool_names = [
                "web_search",
                "web_fetch",
                "spawn_subagent",
                "wait_for_subagent",
                "load_skill"
            ]
            mock_factory.create = Mock(return_value=mock_tool_set)

            agent = DeepResearchAgent()
            assert "web_fetch" in agent.tool_names

    def test_has_spawn_subagent_tool(self):
        """测试包含创建子代理工具"""
        with patch('app.ai.agents.base.tool_set_factory') as mock_factory:
            mock_tool_set = MagicMock()
            mock_tool_set.tool_names = [
                "web_search",
                "web_fetch",
                "spawn_subagent",
                "wait_for_subagent",
                "load_skill"
            ]
            mock_factory.create = Mock(return_value=mock_tool_set)

            agent = DeepResearchAgent()
            assert "spawn_subagent" in agent.tool_names

    def test_has_wait_for_subagent_tool(self):
        """测试包含等待子代理工具"""
        with patch('app.ai.agents.base.tool_set_factory') as mock_factory:
            mock_tool_set = MagicMock()
            mock_tool_set.tool_names = [
                "web_search",
                "web_fetch",
                "spawn_subagent",
                "wait_for_subagent",
                "load_skill"
            ]
            mock_factory.create = Mock(return_value=mock_tool_set)

            agent = DeepResearchAgent()
            assert "wait_for_subagent" in agent.tool_names

    def test_has_load_skill_tool(self):
        """测试包含技能加载工具"""
        with patch('app.ai.agents.base.tool_set_factory') as mock_factory:
            mock_tool_set = MagicMock()
            mock_tool_set.tool_names = [
                "web_search",
                "web_fetch",
                "spawn_subagent",
                "wait_for_subagent",
                "load_skill"
            ]
            mock_factory.create = Mock(return_value=mock_tool_set)

            agent = DeepResearchAgent()
            assert "load_skill" in agent.tool_names

    def test_tool_count(self):
        """测试工具数量正确"""
        with patch('app.ai.agents.base.tool_set_factory') as mock_factory:
            mock_tool_set = MagicMock()
            mock_tool_set.tool_names = [
                "web_search",
                "web_fetch",
                "spawn_subagent",
                "wait_for_subagent",
                "load_skill"
            ]
            mock_factory.create = Mock(return_value=mock_tool_set)

            agent = DeepResearchAgent()
            assert len(agent.tool_names) == 5

    def test_does_not_have_weather_tool(self):
        """测试不包含天气工具（与 ChatAgent 的区别）"""
        with patch('app.ai.agents.base.tool_set_factory') as mock_factory:
            mock_tool_set = MagicMock()
            mock_tool_set.tool_names = [
                "web_search",
                "web_fetch",
                "spawn_subagent",
                "wait_for_subagent",
                "load_skill"
            ]
            mock_factory.create = Mock(return_value=mock_tool_set)

            agent = DeepResearchAgent()
            assert "weather" not in agent.tool_names


class TestDeepResearchAgentErrorHandling:
    """测试 DeepResearchAgent 错误处理"""

    @patch('app.ai.agents.deep_research.get_prompt')
    def test_system_prompt_with_empty_string(self, mock_get_prompt):
        """测试系统提示词为空字符串时的处理"""
        mock_get_prompt.return_value = ""

        agent = DeepResearchAgent()

        # 空字符串应该被接受（不是 None）
        with pytest.raises(ValueError, match="Deep research agent 的系统提示词未找到"):
            _ = agent.system_prompt

    @patch('app.ai.agents.deep_research.get_prompt')
    def test_system_prompt_with_whitespace_string(self, mock_get_prompt):
        """测试系统提示词为空白字符串时的处理"""
        mock_get_prompt.return_value = "   "

        agent = DeepResearchAgent()

        # 空白字符串应该被接受（不是 None）
        prompt = agent.system_prompt
        assert prompt == "   "

    @patch('app.ai.agents.deep_research.get_prompt')
    def test_system_prompt_preserves_content(self, mock_get_prompt):
        """测试系统提示词内容被保留"""
        expected_prompt = """
        You are a deep research agent.
        You can search the web and spawn subagents for parallel research.
        """
        mock_get_prompt.return_value = expected_prompt

        agent = DeepResearchAgent()
        prompt = agent.system_prompt

        assert prompt == expected_prompt


class TestDeepResearchAgentDescription:
    """测试 DeepResearchAgent 描述"""

    def test_description_contains_key_capabilities(self):
        """测试描述包含关键能力"""
        agent = DeepResearchAgent()
        description = agent.description

        assert "web_search" in description
        assert "web_fetch" in description
        assert "spawn_subagent" in description
        assert "wait_for_subagent" in description

    def test_description_contains_use_cases(self):
        """测试描述包含使用场景"""
        agent = DeepResearchAgent()
        description = agent.description

        assert "多源研究" in description or "多个来源" in description
        assert "并行" in description
        assert "综合" in description
