"""Agent 注册表模块 - 管理所有内置 Agent 的注册和访问"""

from typing import Any

from app.ai.agents.base import BaseAgent


class AgentRegistry:
    """Agent 注册表类

    负责管理所有内置 Agent 的注册、查询和访问。
    提供统一的接口来获取 Agent 实例和信息。
    """

    def __init__(self, agents: list[BaseAgent] | None = None):
        """初始化 Agent 注册表

        Args:
            agents: Agent 实例列表，可选。如果为 None，则创建空注册表

        Examples:
            >>> registry = AgentRegistry([ChatAgent(), DeepResearchAgent()])
        """
        # 参数验证：确保 agents 是列表或 None
        if agents is not None and not isinstance(agents, list):
            raise TypeError(f"agents 参数必须是 list 或 None，但得到 {type(agents).__name__}")

        # 将 Agent 列表转换为字典，以 agent name 为键
        # 过滤掉 None 值和无效的 agent
        valid_agents = [agent for agent in (agents or []) if agent is not None and isinstance(agent, BaseAgent)]
        self.agents = {agent.name: agent for agent in valid_agents}

    def register(self, agent: BaseAgent):
        """注册一个新的 Agent

        Args:
            agent: 要注册的 Agent 实例

        Raises:
            TypeError: 当 agent 不是 BaseAgent 实例时
            ValueError: 当 agent 为 None 时

        Examples:
            >>> registry = AgentRegistry()
            >>> registry.register(ChatAgent())
        """
        # 参数空值检查
        if agent is None:
            raise ValueError("agent 不能为 None")

        # 参数类型验证
        if not isinstance(agent, BaseAgent):
            raise TypeError(f"期望 BaseAgent 类型，但得到 {type(agent).__name__}")

        # 注册 agent，如果已存在则覆盖
        self.agents[agent.name] = agent

    def get(self, name: str) -> BaseAgent | None:
        """根据名称获取 Agent 实例

        Args:
            name: Agent 名称

        Returns:
            Agent 实例，未找到返回 None

        Examples:
            >>> agent = registry.get("chat")
        """
        # 参数类型验证
        if not isinstance(name, str):
            return None

        # 从注册表中获取 agent
        return self.agents.get(name)

    def has(self, name: str) -> bool:
        """检查是否存在指定名称的 Agent

        Args:
            name: Agent 名称

        Returns:
            存在返回 True，否则返回 False

        Examples:
            >>> if registry.has("chat"):
            ...     agent = registry.get("chat")
        """
        # 参数类型验证
        if not isinstance(name, str):
            return False

        # 检查 name 是否在注册表中
        return name in self.agents

    @property
    def names(self) -> list[str]:
        """获取所有已注册 Agent 的名称列表

        Returns:
            Agent 名称列表

        Examples:
            >>> all_names = registry.names
        """
        return list(self.agents.keys())

    @property
    def infos(self) -> list[dict[str, Any]]:
        """获取所有已注册 Agent 的信息列表

        Returns:
            Agent 信息字典列表，每个字典包含 name、description、system_prompt 等字段

        Examples:
            >>> all_infos = registry.infos
        """
        # 收集所有 agent 的信息，处理 agent.info 可能为 None 的情况
        return [
            agent.info if agent.info is not None
            else {
                "name": agent.name,
                "description": agent.description,
                "system_prompt": agent.system_prompt,
                "tool_names": agent.tool_names,
                "skill_names": agent.skill_names,
            }
            for agent in self.agents.values()
        ]

agent_registry = AgentRegistry()