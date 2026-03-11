"""Skills module for agent capabilities.

This module provides:
- Skill: Single skill representation
- SkillSet: Collection of skills
- skill_registry: Global skill registry for managing skills
"""

import re
from pathlib import Path
from typing import Any

from app.core.logger import logger

from app.ai.skills.skill import Skill
from app.ai.skills.registry import skill_registry

__all__ = [
    "Skill",
    "skill_registry",
    "load_skills_from_filesystem",
]


def load_skills_from_filesystem(skills_dir: Path | None = None) -> list[Skill]:
    """从文件系统加载所有可用技能

    Args:
        skills_dir: 技能目录路径，None 则使用默认目录（skills 文件夹）

    Returns:
        加载的技能列表
    """
    skills_dir = skills_dir or Path(__file__).parent

    if not skills_dir.exists():
        logger.warning(f"Skills directory does not exist: {skills_dir}")
        return []

    skills: list[Skill] = []
    for skill_dir in skills_dir.iterdir():
        if skill_dir.is_dir():
            skill_file = skill_dir / "SKILL.md"
            if skill_file.exists():
                skill = _load_skill_from_file(skill_file, skill_dir.name)
                if skill:
                    skills.append(skill)

    logger.info(f"Loaded {len(skills)} skills from filesystem")
    return skills


def _load_skill_from_file(file_path: Path, name: str) -> Skill | None:
    """从文件路径加载技能

    Args:
        file_path: SKILL.md 文件的路径
        name: 技能名称

    Returns:
        技能对象，加载失败则返回 None
    """
    try:
        content = file_path.read_text(encoding="utf-8")
        metadata, content_without_frontmatter = _parse_frontmatter(content)
        description = metadata.get("description", "") if metadata else ""
        return Skill(
            name=name,
            description=description,
            content=content_without_frontmatter,
            metadata=metadata,
        )
    except Exception as e:
        logger.error(f"Failed to load skill file {file_path}: {e}")
        return None


def _parse_frontmatter(content: str) -> tuple[dict[str, Any], str]:
    """从 markdown 内容中解析 YAML frontmatter

    Args:
        content: 可能包含 frontmatter 的原始 markdown 内容

    Returns:
        (元数据字典, 去除 frontmatter 的内容) 元组
    """
    if not content or not content.startswith("---"):
        return {}, content

    match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
    if not match:
        return {}, content

    try:
        import yaml

        metadata = yaml.safe_load(match.group(1)) or {}
    except Exception as e:
        logger.error(f"YAML parsing error: {e}")
        metadata = {}

    # 返回去除 frontmatter 的内容
    content_without = content[match.end():].strip()
    return metadata, content_without


# 模块加载时自动从文件系统加载技能并注册到注册表
def _initialize_skills() -> None:
    """初始化技能：从文件系统加载并注册到注册表"""
    skills = load_skills_from_filesystem()
    for skill in skills:
        skill_registry.register(skill)


_initialize_skills()
