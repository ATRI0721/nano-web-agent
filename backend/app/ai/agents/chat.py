"""Chat Agent 模块 - 生活助手智能代理"""

from datetime import datetime

from app.ai.agents.base import BaseAgent
from app.ai.prompts import get_prompt


class ChatAgent(BaseAgent):
    """生活助手 Agent

    一个温暖贴心的生活助手，专注于为用户的日常生活提供实用建议和帮助。
    可以查询天气、搜索生活资讯、提供情感支持和个人成长建议。
    """
    def __init__(self):
        tool_names = ["get_weather", "web_search", "web_fetch", "load_skill"]
        skill_names = ["high_eq_response", "learning_plan"]
        super().__init__(tool_names, skill_names)

    @property
    def name(self) -> str:
        """获取 Agent 名称"""
        return "chat"

    @property
    def description(self) -> str:
        """获取 Agent 描述"""
        return "温暖贴心的生活助手，为日常生活提供实用建议和帮助。"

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
            prompt = get_prompt("builtin", "chat")

            # 验证提示词是否存在
            if not prompt:
                raise ValueError("Chat agent 的系统提示词未找到")

            # 获取当前时间信息
            now = datetime.now()
            current_date = now.strftime("%Y年%m月%d日")
            current_time = now.strftime("%H:%M")
            weekday = now.strftime("%A")
            weekday_zh = {
                "Monday": "星期一",
                "Tuesday": "星期二",
                "Wednesday": "星期三",
                "Thursday": "星期四",
                "Friday": "星期五",
                "Saturday": "星期六",
                "Sunday": "星期日",
            }.get(weekday, weekday)

            # 构建时间上下文信息
            time_context = f"""- 日期：{current_date}
- 时间：{current_time}
- 星期：{weekday_zh}"""

            # 替换提示词中的时间上下文占位符
            prompt = prompt.replace("<!-- TIME_CONTEXT -->", time_context)

            return prompt
        except Exception as e:
            # 捕获所有异常，提供友好的错误信息
            raise ValueError(f"获取 Chat agent 系统提示词失败: {str(e)}") from e
