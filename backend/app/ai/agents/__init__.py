"""Agent 模块 - 管理所有内置 Agent 的注册和访问"""

from app.ai.agents.base import BaseAgent
from app.ai.agents.chat import ChatAgent
from app.ai.agents.deep_research import DeepResearchAgent
from app.ai.agents.registry import agent_registry
from app.ai.agents.subagent import SubagentAgent
from app.ai.agents.deepwiki import DeepWikiAgent
from app.ai.agents.manager import AgentManager

# 全局 Agent 注册表实例
# 预注册所有内置 Agent
def _register_builtin_agents():
    """注册所有内置 Agent 到全局注册表"""
    builtin_agents = [
        ChatAgent(),
        DeepResearchAgent(),
        SubagentAgent(),
        DeepWikiAgent(),
    ]
    for agent in builtin_agents:
        agent_registry.register(agent)

# 初始化内置 Agent
_register_builtin_agents()

__all__ = [
    "BaseAgent",
    "agent_registry",
    "ChatAgent",
    "DeepResearchAgent",
    "SubagentAgent",
    "DeepWikiAgent",
    "AgentManager",
]
