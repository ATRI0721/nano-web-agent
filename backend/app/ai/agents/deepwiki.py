"""DeepWiki Agent 模块 - GitHub 仓库文档分析智能代理"""

from app.ai.agents.base import BaseAgent
from app.ai.prompts import get_prompt


class DeepWikiAgent(BaseAgent):
    """DeepWiki Agent

    专注于分析和理解 GitHub 仓库的智能代理。

    主要能力：
    - 使用 read_wiki_structure 获取仓库文档主题列表
    - 使用 read_wiki_contents 深入阅读仓库文档内容
    - 使用 ask_question 对仓库进行智能提问和获取上下文相关的答案

    适用场景：
    - 快速了解一个 GitHub 仓库的结构和功能
    - 查询特定仓库的使用方法和 API 文档
    - 对多个仓库进行对比分析
    - 获取仓库相关的技术问题和答案
    """

    def __init__(self):
        """初始化 DeepWiki Agent

        配置可用的工具集，包括：
        - deepwiki-read_wiki_structure: 读取仓库文档结构
        - deepwiki-read_wiki_contents: 读取仓库文档内容
        - deepwiki-ask_question: 向仓库提问
        """
        tool_names = [
            "deepwiki-read_wiki_structure",
            "deepwiki-read_wiki_contents",
            "deepwiki-ask_question",
        ]
        super().__init__(tool_names)

    @property
    def name(self) -> str:
        """获取 Agent 名称"""
        return "deepwiki"

    @property
    def description(self) -> str:
        """获取 Agent 描述"""
        return """GitHub 仓库文档分析代理，帮助快速理解和查询开源项目。

主要能力：
- 使用 read_wiki_structure 获取仓库文档主题列表
- 使用 read_wiki_contents 深入阅读仓库文档内容
- 使用 ask_question 对仓库进行智能提问和获取上下文相关的答案

适用场景：
- 快速了解一个 GitHub 仓库的结构和功能
- 查询特定仓库的使用方法和 API 文档
- 对多个仓库进行对比分析（最多支持 10 个仓库）
- 获取仓库相关的技术问题和答案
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
            prompt = get_prompt("builtin", "deepwiki")

            # 验证提示词是否存在
            if not prompt:
                raise ValueError("DeepWiki agent 的系统提示词未找到")

            return prompt
        except Exception as e:
            # 捕获所有异常，提供友好的错误信息
            raise ValueError(f"获取 DeepWiki agent 系统提示词失败: {str(e)}") from e
