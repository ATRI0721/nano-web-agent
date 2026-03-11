"""技能注册表 - 动态技能管理"""

from app.ai.skills.skill import Skill
from app.core.logger import logger


class SkillRegistry:
    """技能注册表（单例模式）

    负责：
    - 注册和管理所有可用技能
    - 提供技能加载和查询接口
    """

    def __init__(self):
        """初始化注册表"""
        self._skills: dict[str, Skill] = {}

    def register(self, skill: Skill) -> None:
        """注册技能

        Args:
            skill: 要注册的技能实例
        """
        self._skills[skill.name] = skill
        logger.debug(f"Registered skill: {skill.name}")

    def unregister(self, name: str) -> None:
        """注销技能

        Args:
            name: 技能名称
        """
        self._skills.pop(name, None)
        logger.debug(f"Unregistered skill: {name}")

    def get(self, name: str) -> Skill | None:
        """根据名称获取技能

        Args:
            name: 技能名称

        Returns:
            技能实例，如果不存在则返回 None
        """
        return self._skills.get(name)

    def has(self, name: str) -> bool:
        """检查技能是否已注册

        Args:
            name: 技能名称

        Returns:
            如果技能已注册返回 True，否则返回 False
        """
        return name in self._skills

    def to_xml_summary(self, skill_names: list[str]) -> str:
        """获取指定技能的 XML 摘要

        Args:
            skill_names: 技能名称列表

        Returns:
            用于系统提示词的 XML 格式技能摘要
        """
        if not skill_names:
            return ""

        lines = ["<skills>"]
        for name in skill_names:
            skill = self.get(name)
            if skill:
                lines.append(skill.to_xml_summary())
        lines.append("</skills>")

        return "\n".join(lines)

    def to_formatted_content(self, skill_names: list[str]) -> str:
        """获取指定技能的格式化内容

        Args:
            skill_names: 技能名称列表

        Returns:
            指定技能的格式化 markdown 内容
        """
        if not skill_names:
            return ""

        parts = []
        for name in skill_names:
            skill = self.get(name)
            if skill:
                parts.append(skill.to_formatted_content())
        return "\n\n---\n\n".join(parts)

    @property
    def skill_names(self) -> list[str]:
        """获取已注册技能名称列表"""
        return list(self._skills.keys())

    @property
    def skills(self) -> list[Skill]:
        """获取所有技能实例列表"""
        return list(self._skills.values())

    def __len__(self) -> int:
        """获取已注册技能数量"""
        return len(self._skills)

    def __contains__(self, name: str) -> bool:
        """检查技能是否已注册（支持 in 操作符）"""
        return name in self._skills

    def __repr__(self) -> str:
        """字符串表示"""
        return f"SkillRegistry(skills={len(self)})"


# 全局技能注册表实例
skill_registry = SkillRegistry()
