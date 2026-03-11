"""Tool for loading full skill content on demand."""

from typing import Any

from app.ai.tools.base import Tool
from app.application.schema.message import ToolExecutionMessage
from app.core.logger import logger


class LoadSkillTool(Tool):
    """
    Load complete skill content when needed.

    This tool allows agents to access full skill instructions
    on-demand, enabling efficient token usage.
    """

    def __init__(self):
        self._skill_registry = None  # 延迟导入

    @property
    def name(self) -> str:
        return "load_skill"

    @property
    def description(self) -> str:
        return """Load the complete content of a specific skill.

Use this tool when you need detailed instructions for a specific task. The skill content will provide comprehensive guidance, examples, and best practices.

Available skills are listed in your system prompt under "Available Skills".

Only load skills that are relevant to the current task to minimize token usage."""

    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "skill_name": {
                    "type": "string",
                    "description": "Name of the skill to load. Must be one of the available skills listed in your system prompt."
                }
            },
            "required": ["skill_name"],
            "additionalProperties": False
        }

    async def execute(
        self,
        execution_message: ToolExecutionMessage,
        skill_name: str,
    ) -> str:
        """Load and return the full content of a skill."""
        # 延迟导入避免循环依赖
        if self._skill_registry is None:
            from app.ai.skills import skill_registry
            self._skill_registry = skill_registry

        try:
            # 获取 skill
            skill = self._skill_registry.get(skill_name)

            if not skill:
                return f"""Error: Skill '{skill_name}' not found.

Please check the skill name and try again."""

            # 返回格式化的 skill 内容
            return f"""# Skill: {skill.name}

{skill.description}

---

{skill.content}"""

        except Exception as e:
            logger.error(f"Failed to load skill '{skill_name}': {e}")
            return f"Error: Failed to load skill '{skill_name}' - {str(e)}"
