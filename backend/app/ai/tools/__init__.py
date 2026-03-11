"""AI 工具包 - 工具注册和管理

提供 Agent 可用的工具集，包括天气查询、网络搜索等
"""

from app.ai.tools.registry import tool_registry
from app.ai.tools import weather, web, subagent, memory
from app.ai.tools.skill_loader import LoadSkillTool


def register_all_tools() -> None:
    """注册所有默认工具

    将系统内置工具注册到全局工具注册表
    """
    tool_registry.register(weather.WeatherTool())
    tool_registry.register(web.WebSearchTool())
    tool_registry.register(web.WebFetchTool())
    tool_registry.register(subagent.SpawnTool())
    tool_registry.register(subagent.WaitForSubagentTool())
    tool_registry.register(LoadSkillTool())
    tool_registry.register(memory.MemoryTool())


# 自动注册所有工具
register_all_tools()

__all__ = [
    "tool_registry"
]
