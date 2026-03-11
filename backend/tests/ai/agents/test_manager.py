"""单元测试：AgentManager

测试 AgentManager 的：
1. 获取内置 Agent
2. 获取用户自定义 Agent
3. 参数验证
4. 错误处理
5. _Agent 动态 Agent 类
"""

import pytest
from unittest.mock import AsyncMock, Mock, patch, MagicMock

from app.ai.agents.manager import AgentManager, _Agent
from app.ai.agents.base import BaseAgent


class TestAgentManagerGetAgent:
    """测试 AgentManager.get_agent 方法"""

    @pytest.mark.asyncio
    async def test_get_builtin_agent_by_name(self):
        """测试通过名称获取内置 Agent"""
        mock_agent = MagicMock(spec=BaseAgent)
        mock_agent.name = "chat"

        with patch('app.ai.agents.manager.agent_registry') as mock_registry:
            mock_registry.get = Mock(return_value=mock_agent)

            agent = await AgentManager.get_agent("chat")

            assert agent is not None
            assert agent.name == "chat"
            mock_registry.get.assert_called_once_with("chat")

    @pytest.mark.asyncio
    async def test_get_builtin_agent_not_found(self):
        """测试获取不存在的内置 Agent 返回 None"""
        with patch('app.ai.agents.manager.agent_registry') as mock_registry:
            mock_registry.get = Mock(return_value=None)

            agent = await AgentManager.get_agent("nonexistent")

            assert agent is None

    @pytest.mark.asyncio
    async def test_get_custom_agent_by_email_and_name(self):
        """测试通过邮箱和名称获取用户自定义 Agent"""
        config_dict = {
            "name": "my_agent",
            "description": "My custom agent",
            "system_prompt": "You are my agent",
            "tool_names": ["weather", "web_search"],
            "skill_names": []
        }

        with patch('app.ai.agents.manager.agent_repository') as mock_repo:
            mock_repo.get_agent = AsyncMock(return_value=config_dict)

            agent = await AgentManager.get_agent("user@example.com:my_agent")

            assert agent is not None
            assert agent.name == "my_agent"
            assert agent.description == "My custom agent"
            mock_repo.get_agent.assert_called_once_with("user@example.com", "my_agent")

    @pytest.mark.asyncio
    async def test_get_custom_agent_not_found(self):
        """测试获取不存在的用户自定义 Agent 返回 None"""
        with patch('app.ai.agents.manager.agent_repository') as mock_repo:
            mock_repo.get_agent = AsyncMock(return_value=None)

            agent = await AgentManager.get_agent("user@example.com:my_agent")

            assert agent is None

    @pytest.mark.asyncio
    async def test_get_custom_agent_incomplete_config(self):
        """测试配置不完整时返回 None"""
        # 缺少 system_prompt
        config_dict = {
            "name": "my_agent",
            "description": "My custom agent",
            "tool_names": ["weather"]
            # 缺少 system_prompt
        }

        with patch('app.ai.agents.manager.agent_repository') as mock_repo:
            mock_repo.get_agent = AsyncMock(return_value=config_dict)

            agent = await AgentManager.get_agent("user@example.com:my_agent")

            assert agent is None

    @pytest.mark.asyncio
    async def test_get_agent_with_empty_string(self):
        """测试空字符串返回 None"""
        agent = await AgentManager.get_agent("")
        assert agent is None

    @pytest.mark.asyncio
    async def test_get_agent_with_none(self):
        """测试 None 返回 None"""
        agent = await AgentManager.get_agent(None)
        assert agent is None

    @pytest.mark.asyncio
    async def test_get_agent_with_non_string(self):
        """测试非字符串参数返回 None"""
        agent = await AgentManager.get_agent(123)
        assert agent is None

    @pytest.mark.asyncio
    async def test_get_agent_with_invalid_format(self):
        """测试无效格式返回 None"""
        agent = await AgentManager.get_agent("a:b:c")
        assert agent is None

    @pytest.mark.asyncio
    async def test_get_agent_with_trailing_colon(self):
        """测试尾部冒号格式返回 None"""
        agent = await AgentManager.get_agent("user@example.com:")
        assert agent is None

    @pytest.mark.asyncio
    async def test_get_agent_with_leading_colon(self):
        """测试前导冒号格式返回 None"""
        agent = await AgentManager.get_agent(":my_agent")
        assert agent is None


class Test_Agent:
    """测试 _Agent 动态 Agent 类"""

    def test_init_with_complete_config(self):
        """测试使用完整配置初始化"""
        config_dict = {
            "name": "test_agent",
            "description": "Test description",
            "system_prompt": "Test prompt",
            "tool_names": ["weather", "web_search"],
            "skill_names": ["test_skill"]
        }

        with patch('app.ai.agents.base.skill_set_factory') as mock_skill_factory:
            mock_skill_set = MagicMock()
            mock_skill_set.skill_names = ["test_skill"]
            mock_skill_set.skills = []
            mock_skill_factory.create = Mock(return_value=mock_skill_set)

            agent = _Agent(config_dict)

            assert agent.name == "test_agent"
            assert agent.description == "Test description"
            assert agent.system_prompt == "Test prompt"
            assert agent.tool_names == ["weather", "web_search"]
            assert agent.skill_names == ["test_skill"]

    def test_init_with_minimal_config(self):
        """测试使用最小配置初始化"""
        config_dict = {
            "name": "test_agent",
            "description": "Test description",
            "system_prompt": "Test prompt",
            "tool_names": ["weather"]
        }

        with patch('app.ai.agents.base.skill_set_factory') as mock_skill_factory:
            mock_skill_set = MagicMock()
            mock_skill_set.skill_names = []
            mock_skill_set.skills = []
            mock_skill_factory.create = Mock(return_value=mock_skill_set)

                agent = _Agent(config_dict)

                assert agent.name == "test_agent"
                assert agent.description == "Test description"
                assert agent.system_prompt == "Test prompt"
                assert agent.tool_names == ["weather"]
                assert agent.skill_names == []

    def test_init_with_empty_tool_names(self):
        """测试空工具列表初始化"""
        config_dict = {
            "name": "test_agent",
            "description": "Test description",
            "system_prompt": "Test prompt",
            "tool_names": []
        }

        with patch('app.ai.agents.base.skill_set_factory') as mock_skill_factory:
            mock_skill_set = MagicMock()
            mock_skill_set.skill_names = []
            mock_skill_set.skills = []
            mock_skill_factory.create = Mock(return_value=mock_skill_set)

            agent = _Agent(config_dict)

            assert agent.tool_names == []

    def test_init_with_default_values(self):
        """测试使用默认值初始化"""
        config_dict = {
            "name": "test_agent",
            "description": "Test description",
            "system_prompt": "Test prompt",
            "tool_names": ["weather"]
        }

        with patch('app.ai.agents.base.skill_set_factory') as mock_skill_factory:
            mock_skill_set = MagicMock()
            mock_skill_set.skill_names = []
            mock_skill_set.skills = []
            mock_skill_factory.create = Mock(return_value=mock_skill_set)

                agent = _Agent(config_dict)

                # skill_names 应该使用默认值 []
                assert agent.skill_names == []

    def test_init_without_skill_names_in_config(self):
        """测试配置中没有 skill_names 字段"""
        config_dict = {
            "name": "test_agent",
            "description": "Test description",
            "system_prompt": "Test prompt",
            "tool_names": ["weather"]
        }

        with patch('app.ai.agents.base.skill_set_factory') as mock_skill_factory:
            mock_skill_set = MagicMock()
            mock_skill_set.skill_names = []
            mock_skill_set.skills = []
            mock_skill_factory.create = Mock(return_value=mock_skill_set)

                agent = _Agent(config_dict)

                assert agent.skill_names == []

    def test_name_property(self):
        """测试 name 属性"""
        config_dict = {
            "name": "my_agent",
            "description": "My agent",
            "system_prompt": "Prompt",
            "tool_names": []
        }

        with patch('app.ai.agents.base.skill_set_factory') as mock_skill_factory:
            mock_skill_set = MagicMock()
            mock_skill_set.skill_names = []
            mock_skill_set.skills = []
            mock_skill_factory.create = Mock(return_value=mock_skill_set)

            agent = _Agent(config_dict)
            assert agent.name == "my_agent"

    def test_description_property(self):
        """测试 description 属性"""
        config_dict = {
            "name": "my_agent",
            "description": "Custom description",
            "system_prompt": "Prompt",
            "tool_names": []
        }

        with patch('app.ai.agents.base.tool_set_factory') as mock_factory:
            with patch('app.ai.agents.base.skill_set_factory') as mock_skill_factory:
                mock_tool_set = MagicMock()
                mock_tool_set.tool_names = []
                mock_tool_set.tool_definitions = []
                mock_factory.create = Mock(return_value=mock_tool_set)

                mock_skill_set = MagicMock()
                mock_skill_set.skill_names = []
                mock_skill_set.skills = []
                mock_skill_factory.create = Mock(return_value=mock_skill_set)

                agent = _Agent(config_dict)
                assert agent.description == "Custom description"

    def test_system_prompt_property(self):
        """测试 system_prompt 属性"""
        config_dict = {
            "name": "my_agent",
            "description": "My agent",
            "system_prompt": "Custom system prompt",
            "tool_names": []
        }

        with patch('app.ai.agents.base.tool_set_factory') as mock_factory:
            with patch('app.ai.agents.base.skill_set_factory') as mock_skill_factory:
                mock_tool_set = MagicMock()
                mock_tool_set.tool_names = []
                mock_tool_set.tool_definitions = []
                mock_factory.create = Mock(return_value=mock_tool_set)

                mock_skill_set = MagicMock()
                mock_skill_set.skill_names = []
                mock_skill_set.skills = []
                mock_skill_factory.create = Mock(return_value=mock_skill_set)

                agent = _Agent(config_dict)
                assert agent.system_prompt == "Custom system prompt"

    def test_is_instance_of_base_agent(self):
        """测试 _Agent 是 BaseAgent 的实例"""
        config_dict = {
            "name": "my_agent",
            "description": "My agent",
            "system_prompt": "Prompt",
            "tool_names": []
        }

        with patch('app.ai.agents.base.tool_set_factory') as mock_factory:
            with patch('app.ai.agents.base.skill_set_factory') as mock_skill_factory:
                mock_tool_set = MagicMock()
                mock_tool_set.tool_names = []
                mock_tool_set.tool_definitions = []
                mock_factory.create = Mock(return_value=mock_tool_set)

                mock_skill_set = MagicMock()
                mock_skill_set.skill_names = []
                mock_skill_set.skills = []
                mock_skill_factory.create = Mock(return_value=mock_skill_set)

                agent = _Agent(config_dict)
                assert isinstance(agent, BaseAgent)


class TestAgentManagerEdgeCases:
    """测试 AgentManager 边界情况"""

    @pytest.mark.asyncio
    async def test_get_agent_with_special_characters_in_email(self):
        """测试邮箱中包含特殊字符"""
        config_dict = {
            "name": "my_agent",
            "description": "My agent",
            "system_prompt": "Prompt",
            "tool_names": ["weather"]
        }

        with patch('app.ai.agents.manager.agent_repository') as mock_repo:
            mock_repo.get_agent = AsyncMock(return_value=config_dict)

            agent = await AgentManager.get_agent("user+tag@example.com:my_agent")

            assert agent is not None
            mock_repo.get_agent.assert_called_once_with("user+tag@example.com", "my_agent")

    @pytest.mark.asyncio
    async def test_get_agent_with_underscore_in_name(self):
        """测试 Agent 名称中包含下划线"""
        config_dict = {
            "name": "my_custom_agent",
            "description": "My agent",
            "system_prompt": "Prompt",
            "tool_names": ["weather"]
        }

        with patch('app.ai.agents.manager.agent_repository') as mock_repo:
            mock_repo.get_agent = AsyncMock(return_value=config_dict)

            agent = await AgentManager.get_agent("user@example.com:my_custom_agent")

            assert agent is not None
            assert agent.name == "my_custom_agent"

    @pytest.mark.asyncio
    async def test_get_agent_with_hyphen_in_name(self):
        """测试 Agent 名称中包含连字符"""
        config_dict = {
            "name": "my-custom-agent",
            "description": "My agent",
            "system_prompt": "Prompt",
            "tool_names": ["weather"]
        }

        with patch('app.ai.agents.manager.agent_repository') as mock_repo:
            mock_repo.get_agent = AsyncMock(return_value=config_dict)

            agent = await AgentManager.get_agent("user@example.com:my-custom-agent")

            assert agent is not None
            assert agent.name == "my-custom-agent"

    @pytest.mark.asyncio
    async def test_get_builtin_agent_with_colon_in_name(self):
        """测试内置 Agent 名称包含冒号（如果有的话）"""
        # 这种情况应该按内置 agent 处理（只有一个冒号分隔符）
        mock_agent = MagicMock(spec=BaseAgent)
        mock_agent.name = "chat:advanced"

        with patch('app.ai.agents.manager.agent_registry') as mock_registry:
            mock_registry.get = Mock(return_value=mock_agent)

            agent = await AgentManager.get_agent("chat:advanced")

            assert agent is not None
            mock_registry.get.assert_called_once_with("chat:advanced")
