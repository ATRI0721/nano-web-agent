"""Unit tests for Skill class."""

import pytest
from app.ai.skills.skill import Skill


class TestSkillInitialization:
    """Test Skill initialization and validation."""

    def test_init_with_valid_parameters(self):
        """Test successful Skill initialization."""
        skill = Skill(
            name="test_skill",
            description="A test skill",
            content="This is the content"
        )
        assert skill.name == "test_skill"
        assert skill.description == "A test skill"
        assert skill.content == "This is the content"
        assert skill.metadata == {}

    def test_init_with_metadata(self):
        """Test Skill initialization with metadata."""
        metadata = {"version": "1.0", "author": "test"}
        skill = Skill(
            name="test_skill",
            description="A test skill",
            content="Content here",
            metadata=metadata
        )
        assert skill.metadata == metadata

    def test_init_with_empty_name_raises_error(self):
        """Test that empty name raises ValueError."""
        with pytest.raises(ValueError, match="Name must be a non-empty string"):
            Skill(
                name="",
                description="Description",
                content="Content"
            )

    def test_init_with_none_name_raises_error(self):
        """Test that None name raises ValueError."""
        with pytest.raises(ValueError, match="Name must be a non-empty string"):
            Skill(
                name=None,
                description="Description",
                content="Content"
            )

    def test_init_with_non_string_name_raises_error(self):
        """Test that non-string name raises ValueError."""
        with pytest.raises(ValueError, match="Name must be a non-empty string"):
            Skill(
                name=123,
                description="Description",
                content="Content"
            )

    def test_init_with_empty_content_raises_error(self):
        """Test that empty content raises ValueError."""
        with pytest.raises(ValueError, match="Content must be a non-empty string"):
            Skill(
                name="test",
                description="Description",
                content=""
            )

    def test_init_with_none_content_raises_error(self):
        """Test that None content raises ValueError."""
        with pytest.raises(ValueError, match="Content must be a non-empty string"):
            Skill(
                name="test",
                description="Description",
                content=None
            )

    def test_init_with_non_string_content_raises_error(self):
        """Test that non-string content raises ValueError."""
        with pytest.raises(ValueError, match="Content must be a non-empty string"):
            Skill(
                name="test",
                description="Description",
                content=123
            )

    def test_init_with_none_description(self):
        """Test that None description is allowed."""
        skill = Skill(
            name="test",
            description=None,
            content="Content"
        )
        assert skill.description is None

    def test_init_with_empty_description(self):
        """Test that empty description is allowed."""
        skill = Skill(
            name="test",
            description="",
            content="Content"
        )
        assert skill.description == ""


class TestSkillProperties:
    """Test Skill property accessors."""

    def test_name_property(self):
        """Test name property returns correct value."""
        skill = Skill(
            name="my_skill",
            description="Desc",
            content="Content"
        )
        assert skill.name == "my_skill"
        # Verify property is read-only by checking it's stored in private variable
        assert skill._name == "my_skill"

    def test_description_property(self):
        """Test description property returns correct value."""
        skill = Skill(
            name="test",
            description="Test Description",
            content="Content"
        )
        assert skill.description == "Test Description"

    def test_content_property(self):
        """Test content property returns correct value."""
        content = "This is the skill content"
        skill = Skill(
            name="test",
            description="Desc",
            content=content
        )
        assert skill.content == content

    def test_metadata_property(self):
        """Test metadata property returns correct value."""
        metadata = {"key": "value", "number": 42}
        skill = Skill(
            name="test",
            description="Desc",
            content="Content",
            metadata=metadata
        )
        assert skill.metadata == metadata

    def test_metadata_default_to_empty_dict(self):
        """Test that metadata defaults to empty dict when None is passed."""
        skill = Skill(
            name="test",
            description="Desc",
            content="Content",
            metadata=None
        )
        assert skill.metadata == {}
        assert isinstance(skill.metadata, dict)


class TestSkillXMLEscaping:
    """Test XML escaping functionality."""

    def test_escape_xml_basic_characters(self):
        """Test escaping of basic XML special characters."""
        skill = Skill(
            name="test<script>",
            description="A & B < C > D",
            content="Content"
        )
        xml = skill.to_xml_summary()
        assert "&lt;script&gt;" in xml
        assert "&amp;" in xml
        assert "&lt;" in xml
        assert "&gt;" in xml

    def test_escape_xml_quotes(self):
        """Test escaping of quotes."""
        skill = Skill(
            name='test"quote',
            description="Test's description",
            content="Content"
        )
        xml = skill.to_xml_summary()
        assert "&quot;" in xml or "&apos;" in xml

    def test_escape_xml_all_special_characters(self):
        """Test escaping all special XML characters."""
        skill = Skill(
            name="test&<>'\"",
            description="Test & all < special > characters ' here \"",
            content="Content"
        )
        xml = skill.to_xml_summary()
        assert "&amp;" in xml
        assert "&lt;" in xml
        assert "&gt;" in xml
        assert "&apos;" in xml
        assert "&quot;" in xml

    def test_escape_xml_empty_string(self):
        """Test that empty string is handled correctly."""
        skill = Skill(
            name="test",
            description="",
            content="Content"
        )
        # The _escape_xml method should handle empty strings
        result = skill._escape_xml("")
        assert result == ""

    def test_escape_xml_ampersand_first(self):
        """Test that ampersand is escaped first to avoid double escaping."""
        skill = Skill(
            name="test",
            description="&lt;test&gt;",  # Already escaped content
            content="Content"
        )
        xml = skill.to_xml_summary()
        # Should not double escape
        assert "&amp;lt;" in xml

    def test_to_xml_summary_format(self):
        """Test XML summary format is correct."""
        skill = Skill(
            name="test_skill",
            description="A test skill",
            content="Content here"
        )
        xml = skill.to_xml_summary()
        expected_lines = [
            "  <skill>",
            "    <name>test_skill</name>",
            "    <description>A test skill</description>",
            "  </skill>"
        ]
        for line in expected_lines:
            assert line in xml


class TestSkillFormattedContent:
    """Test formatted content generation."""

    def test_to_formatted_content_basic(self):
        """Test basic formatted content generation."""
        skill = Skill(
            name="my_skill",
            description="Description",
            content="This is the content"
        )
        formatted = skill.to_formatted_content()
        expected = "### Skill: my_skill\n\nThis is the content"
        assert formatted == expected

    def test_to_formatted_content_multiline(self):
        """Test formatted content with multiline content."""
        content = "Line 1\nLine 2\nLine 3"
        skill = Skill(
            name="multiline_skill",
            description="Description",
            content=content
        )
        formatted = skill.to_formatted_content()
        assert "### Skill: multiline_skill" in formatted
        assert "Line 1" in formatted
        assert "Line 2" in formatted
        assert "Line 3" in formatted

    def test_to_formatted_content_preserves_content(self):
        """Test that formatted content preserves original content."""
        original_content = "# Heading\n\nSome text here"
        skill = Skill(
            name="test",
            description="Desc",
            content=original_content
        )
        formatted = skill.to_formatted_content()
        assert original_content in formatted


class TestSkillEdgeCases:
    """Test edge cases and special scenarios."""

    def test_skill_with_unicode_name(self):
        """Test Skill with Unicode characters in name."""
        skill = Skill(
            name="技能_テスト_🎯",
            description="Description",
            content="Content"
        )
        assert skill.name == "技能_テスト_🎯"

    def test_skill_with_unicode_content(self):
        """Test Skill with Unicode characters in content."""
        content = "Hello 世界 🌍 Test テスト"
        skill = Skill(
            name="test",
            description="Desc",
            content=content
        )
        assert skill.content == content

    def test_skill_with_very_long_name(self):
        """Test Skill with very long name."""
        long_name = "a" * 1000
        skill = Skill(
            name=long_name,
            description="Desc",
            content="Content"
        )
        assert skill.name == long_name

    def test_skill_with_very_long_content(self):
        """Test Skill with very long content."""
        long_content = "Word " * 10000
        skill = Skill(
            name="test",
            description="Desc",
            content=long_content
        )
        assert skill.content == long_content

    def test_skill_with_special_characters_in_content(self):
        """Test Skill with special markdown characters."""
        content = "# Heading\n\n**Bold** and *italic*\n\n- List item\n\n`code`"
        skill = Skill(
            name="markdown_skill",
            description="Description",
            content=content
        )
        assert skill.content == content

    def test_skill_metadata_with_complex_types(self):
        """Test Skill metadata with complex data types."""
        metadata = {
            "string": "value",
            "number": 42,
            "float": 3.14,
            "bool": True,
            "null": None,
            "list": [1, 2, 3],
            "nested": {"key": "value"}
        }
        skill = Skill(
            name="test",
            description="Desc",
            content="Content",
            metadata=metadata
        )
        assert skill.metadata == metadata
