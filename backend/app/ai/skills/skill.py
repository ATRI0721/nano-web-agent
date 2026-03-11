"""带有元数据和内容的单个 skill 表示。"""

from typing import Any


class Skill:
    """单个 skill 表示

    Skill 是一个 markdown 文件（SKILL.md），用于指导代理
    如何使用特定工具或执行特定任务
    """

    def __init__(
        self,
        name: str,
        description: str,
        content: str,
        metadata: dict[str, Any] | None = None,
    ):
        """初始化 skill

        Args:
            name: Skill 名称（目录名）
            description: Skill 描述（来自 frontmatter）
            content: Skill 的 markdown 内容（不包含 frontmatter）
            metadata: 解析后的 YAML frontmatter 元数据

        Raises:
            ValueError: 参数无效时
        """
        if not name or not isinstance(name, str):
            raise ValueError("Name must be a non-empty string")
        if not content or not isinstance(content, str):
            raise ValueError("Content must be a non-empty string")

        self._name = name
        self._description = description
        self._content = content
        self._metadata = metadata or {}

    @property
    def name(self) -> str:
        """Skill 名称"""
        return self._name

    @property
    def description(self) -> str:
        """Skill 描述"""
        return self._description

    @property
    def content(self) -> str:
        """Skill markdown 内容"""
        return self._content

    @property
    def metadata(self) -> dict[str, Any]:
        """来自 frontmatter 的 skill 元数据"""
        return self._metadata

    def to_xml_summary(self) -> str:
        """将 skill 转换为用于系统提示词的 XML 格式"""
        name = self._escape_xml(self._name)
        desc = self._escape_xml(self.description)

        lines = ["  <skill>"]
        lines.append(f"    <name>{name}</name>")
        lines.append(f"    <description>{desc}</description>")
        lines.append("  </skill>")
        return "\n".join(lines)

    def to_formatted_content(self) -> str:
        """将 skill 转换为格式化的 markdown 内容"""
        return f"### Skill: {self._name}\n\n{self._content}"

    def _escape_xml(self, text: str) -> str:
        """转义特殊 XML 字符，防止 XML 注入攻击"""
        if not text:
            return ""
        # 先转义 & 符号，避免重复转义
        text = text.replace("&", "&amp;")
        # 转义其他特殊字符
        text = text.replace("<", "&lt;")
        text = text.replace(">", "&gt;")
        text = text.replace('"', "&quot;")
        text = text.replace("'", "&apos;")
        return text

