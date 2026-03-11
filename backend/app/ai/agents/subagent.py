"""Subagent Agent 模块 - 子代理智能代理"""

from app.ai.agents.base import BaseAgent
from app.ai.prompts import get_prompt


class SubagentAgent(BaseAgent):
    """子代理 Agent

    由父代理派生的子代理，用于独立处理特定任务。
    支持父代理将复杂任务分解为多个子任务，并行或串行执行。
    """

    @property
    def name(self) -> str:
        """获取 Agent 名称"""
        return "subagent"

    @property
    def description(self) -> str:
        """获取 Agent 描述"""
        return "由父代理派生的子代理，用于独立处理特定任务。"

    @property
    def system_prompt(self) -> str:
        """获取系统提示词

        Returns:
            系统提示词字符串

        Raises:
            ValueError: 当提示词未找到时
        """
        try:
            # 从提示词仓库获取系统提示词
            prompt = get_prompt("builtin", "subagent")

            # 验证提示词是否存在
            if not prompt:
                raise ValueError("Subagent agent 的系统提示词未找到")

            return prompt
        except Exception as e:
            # 捕获所有异常，提供友好的错误信息
            raise ValueError(f"获取 Subagent agent 系统提示词失败: {str(e)}") from e

    def __init__(self):
        """初始化 Subagent Agent

        配置可用的工具集，包括：
        - web_search: 网络搜索
        - web_fetch: 网页内容获取
        - load_skill: 技能加载
        """
        # 定义工具列表
        tool_names = ["web_search", "web_fetch", "load_skill"]

        # 调用父类初始化方法
        super().__init__(tool_names)
