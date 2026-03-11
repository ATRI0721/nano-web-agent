"""Agent 基础抽象类模块 - 定义所有 Agent 的通用接口"""

from abc import ABC, abstractmethod
from typing import Any, AsyncGenerator

from app.ai.context.base import Context
from app.ai.llm.base import BaseLLM
from app.ai.schema import AgentResponse
from app.ai.skills import skill_registry
from app.ai.skills.skill import Skill
from app.ai.tools import tool_registry


class BaseAgent(ABC):
    """Agent 基础抽象类

    所有 Agent 必须继承此类并实现抽象属性和方法。
    提供 Agent 的通用功能，包括工具管理、技能管理和对话能力。
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """获取 Agent 名称（抽象属性）

        Returns:
            Agent 名称字符串
        """
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """获取 Agent 描述（抽象属性）

        Returns:
            Agent 描述字符串
        """
        pass

    @property
    @abstractmethod
    def system_prompt(self) -> str:
        """获取系统提示词（抽象属性）

        Returns:
            系统提示词字符串
        """
        pass

    def __init__(
        self,
        tool_names: list[str],
        skill_names: list[str] | None = None
    ):
        """初始化 Agent

        Args:
            tool_names: 工具名称列表
            skill_names: 技能名称列表，可选
        """
        # 保存工具名称列表
        self._tool_names = tool_names

        # 保存技能名称列表
        self._skill_names = skill_names or []

    async def chat(
        self,
        context: Context,
        llm: BaseLLM,
        **kwargs: Any,
    ) -> AsyncGenerator[AgentResponse, None]:
        """与 Agent 进行对话（支持流式输出）

        Args:
            context: 对话上下文对象，包含消息历史和元数据
            llm: 大语言模型实例
            **kwargs: 额外的 Agent 特定参数

        Yields:
            AgentResponse: 包含文本内容或工具调用的响应

        Raises:
            ValueError: 当上下文消息无效时
        """
        # 构建系统提示词
        system_prompt = self.system_prompt

        # 如果 agent 有 skills，添加 skill 元数据
        if self._skill_names:
            skills_summary = skill_registry.to_xml_summary(self._skill_names)
            if skills_summary:
                skills_section = f"""

## Available Skills

You have access to the following skills. Skills contain detailed instructions for specific tasks. Use the `load_skill` tool to load full skill content when needed.

{skills_summary}

When you need detailed guidance on a specific task, use the `load_skill` tool with the skill name to load its complete instructions.
"""
                system_prompt += skills_section

        # 系统提示词需要是 OpenAI 消息格式
        messages = [{"role": "system", "content": system_prompt}]

        # 获取上下文中的对话消息并验证
        context_messages = context.get_openai_messages()
        if not context_messages or not isinstance(context_messages, list):
            raise ValueError("Context messages 必须是非空列表")

        # 将上下文消息添加到消息列表
        messages.extend(context_messages)

        # 获取工具定义并验证
        tool_defs = self.tool_definitions
        if tool_defs is None:
            tool_defs = []

        # 调用 LLM 进行对话，流式返回响应
        async for response in llm.chat(messages, tool_defs, **kwargs):
            yield response

    @property
    def tool_definitions(self) -> list[dict[str, Any]]:
        """获取工具定义（OpenAI 格式）

        Returns:
            工具定义字典列表，用于函数调用
        """
        return tool_registry.get_tool_definitions(self._tool_names)

    @property
    def tool_names(self) -> list[str]:
        """获取工具名称列表

        Returns:
            工具名称列表
        """
        return self._tool_names

    @property
    def skill_names(self) -> list[str]:
        """获取技能名称列表

        Returns:
            技能名称列表
        """
        return self._skill_names

    @property
    def skills(self) -> list[Skill]:
        """获取所有技能对象

        Returns:
            技能对象列表
        """
        result = []
        for name in self._skill_names:
            skill = skill_registry.get(name)
            if skill:
                result.append(skill)
        return result

    @property
    def info(self) -> dict[str, Any]:
        """获取 Agent 信息字典

        Returns:
            包含 Agent 信息的字典，包括：
            - name: Agent 名称
            - description: Agent 描述
            - system_prompt: 系统提示词
            - tool_names: 工具名称列表
            - skill_names: 技能名称列表
        """
        return {
            "name": self.name,
            "description": self.description,
            "system_prompt": self.system_prompt,
            "tool_names": self.tool_names,
            "skill_names": self.skill_names,
        }
