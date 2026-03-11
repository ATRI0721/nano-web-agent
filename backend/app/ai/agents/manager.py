"""Agent 管理器模块 - 负责管理和获取 Agent 实例"""

from typing import Any

from app.ai.agents.base import BaseAgent
from app.ai.agents import agent_registry
from app.ai.repository.agent import agent_repository


class AgentManager:
    """Agent 管理器类

    负责从注册表或数据库中获取 Agent 实例
    """

    @staticmethod
    async def get_agent(agent_name: str) -> BaseAgent | None:
        """根据名称获取 agent 实例

        支持两种格式：
        - "name": 从全局注册表中获取内置 agent
        - "user_email:name": 从数据库获取用户的自定义 agent

        Args:
            agent_name: agent 名称，格式为 "name" 或 "user_email:name"

        Returns:
            agent 实例，未找到或参数无效返回 None

        Examples:
            >>> # 获取内置 agent
            >>> agent = await AgentManager.get_agent("chat")
            >>> # 获取用户自定义 agent
            >>> agent = await AgentManager.get_agent("user@example.com:my_agent")
        """
        # 参数验证：检查 agent_name 是否为非空字符串
        if not agent_name or not isinstance(agent_name, str):
            return None

        # 解析 agent_name
        parts = agent_name.split(':')

        # 情况1：只有一个部分，从全局注册表获取内置 agent
        if len(parts) == 1:
            return agent_registry.get(parts[0])

        # 情况2：两个部分，从数据库获取用户自定义 agent
        elif len(parts) == 2:
            user_email, agent_name = parts

            # 从仓库获取 agent 配置
            config_dict = await agent_repository.get_agent(user_email, agent_name)

            # 验证配置字典包含所有必需字段
            if config_dict and all(k in config_dict for k in ['name', 'description', 'system_prompt', 'tool_names']):
                return _Agent(config_dict)

        # 情况3：格式错误，返回 None
        return None


class _Agent(BaseAgent):
    """动态 Agent 类

    用于从数据库配置创建的 Agent 实例
    """

    def __init__(self, config_dict: dict[str, Any]):
        """初始化动态 Agent

        Args:
            config_dict: Agent 配置字典，必须包含以下字段：
                - name: Agent 名称
                - description: Agent 描述
                - system_prompt: 系统提示词
                - tool_names: 工具名称列表
                - skill_names: 技能名称列表（可选）

        Raises:
            KeyError: 当配置字典缺少必需字段时
        """
        # 从配置字典中提取必需字段，使用 .get() 提供默认值
        self._name = config_dict.get('name', 'unknown')
        self._description = config_dict.get('description', '')
        self._system_prompt = config_dict.get('system_prompt', '')
        self._tool_names = config_dict.get('tool_names', [])
        self._skill_names = config_dict.get('skill_names', [])

        # 调用父类初始化方法
        super().__init__(self._tool_names, self._skill_names)

    @property
    def name(self) -> str:
        """获取 Agent 名称"""
        return self._name

    @property
    def description(self) -> str:
        """获取 Agent 描述"""
        return self._description

    @property
    def system_prompt(self) -> str:
        """获取系统提示词"""
        return self._system_prompt
