"""工具注册表 - 动态工具管理"""

import asyncio
from typing import Any

from app.ai.tools.base import Tool
from app.core.logger import logger


class ToolRegistry:
    """工具注册表（单例模式）

    负责：
    - 注册和管理所有可用工具
    - 提供工具执行接口
    - 作为 ToolService 的全局工具源

    """

    def __init__(self):
        self._tools: dict[str, Tool] = {}


    def register(self, tool: Tool) -> None:
        """注册工具

        Args:
            tool: 要注册的工具实例
        """
        self._tools[tool.name] = tool
        logger.debug(f"Registered tool: {tool.name}")

    def unregister(self, name: str) -> None:
        """注销工具

        Args:
            name: 工具名称
        """
        self._tools.pop(name, None)
        logger.debug(f"Unregistered tool: {name}")

    def get(self, name: str) -> Tool | None:
        """根据名称获取工具

        Args:
            name: 工具名称

        Returns:
            工具实例，如果不存在则返回 None
        """
        return self._tools.get(name)

    def has(self, name: str) -> bool:
        """检查工具是否已注册

        Args:
            name: 工具名称

        Returns:
            如果工具已注册返回 True，否则返回 False
        """
        return name in self._tools

    async def execute(self, name: str, execution_message, params: dict[str, Any]) -> str:
        """执行工具

        Args:
            name: 工具名称
            execution_message: 包含上下文的工具执行消息
            params: 工具参数

        Returns:
            工具执行结果字符串

        Raises:
            KeyError: 如果工具未找到
            ValueError: 如果参数验证失败
        """
        tool = self._tools.get(name)
        if not tool:
            raise KeyError(f"Error: Tool '{name}' not found")

        errors = tool.validate_params(params)
        if errors:
            raise ValueError(f"Error: Invalid parameters for tool '{name}': " + "; ".join(errors))
        return await tool.execute(execution_message, **params)

    @property
    def tool_definitions(self) -> list[dict[str, Any]]:
        """获取所有工具定义（OpenAI 格式）

        Returns:
            工具定义列表
        """
        return [tool.to_schema() for tool in self._tools.values()]

    def get_tool_definitions(self, tool_names: list[str]) -> list[dict[str, Any]]:
        """根据工具名称列表获取工具定义（OpenAI 格式）

        Args:
            tool_names: 工具名称列表

        Returns:
            工具定义列表
        """
        definitions = []
        for name in tool_names:
            tool = self._tools.get(name)
            if tool:
                definitions.append(tool.to_schema())
        return definitions

    @property
    def tool_names(self) -> list[str]:
        """获取已注册工具名称列表

        Returns:
            工具名称列表
        """
        return list(self._tools.keys())

    def __len__(self) -> int:
        """获取已注册工具数量"""
        return len(self._tools)

    def __contains__(self, name: str) -> bool:
        """检查工具是否已注册（支持 in 操作符）"""
        return name in self._tools

    def __repr__(self) -> str:
        """字符串表示"""
        return f"ToolRegistry(tools={len(self)})"


# 全局工具注册表实例
tool_registry = ToolRegistry()