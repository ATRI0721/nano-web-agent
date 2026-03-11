"""Deep Research Agent 模块 - 深度研究智能代理"""

from typing import Any

from app.ai.agents.base import BaseAgent
from app.ai.prompts import get_prompt


class DeepResearchAgent(BaseAgent):
    """深度研究 Agent

    专注于深度研究的智能代理，擅长执行复杂的多源研究任务。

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

    @property
    def name(self) -> str:
        """获取 Agent 名称"""
        return "deep_research"

    @property
    def description(self) -> str:
        """获取 Agent 描述

        Returns:
            Agent 描述字符串，详细说明能力和使用场景
        """
        return """深度研究代理，擅长执行复杂的多源研究任务。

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
            prompt = get_prompt("builtin", "deep_research")

            # 验证提示词是否存在
            if not prompt:
                raise ValueError("Deep research agent 的系统提示词未找到")

            return prompt
        except Exception as e:
            # 捕获所有异常，提供友好的错误信息
            raise ValueError(f"获取 Deep research agent 系统提示词失败: {str(e)}") from e

    def __init__(self):
        """初始化 Deep Research Agent

        配置可用的工具集，包括：
        - web_search: 网页搜索工具
        - web_fetch: 网页内容获取工具
        - spawn_subagent: 创建子代理工具
        - wait_for_subagent: 等待子代理结果工具
        - load_skill: 技能加载工具
        """
        # 定义工具列表
        tool_names = [
            "web_search",
            "web_fetch",
            "spawn_subagent",
            "wait_for_subagent",
            "load_skill"
        ]

        # 调用父类初始化方法
        super().__init__(tool_names)
