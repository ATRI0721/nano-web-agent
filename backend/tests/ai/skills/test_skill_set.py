"""Unit tests for SkillSet class."""

import pytest
from app.ai.skills.skill import Skill
from app.ai.skills.skill_set import SkillSet


class TestSkillSetInitialization:
    """Test SkillSet initialization."""

    def test_init_with_empty_dict(self):
        """Test initialization with no skills."""
        skill_set = SkillSet()
        assert skill_set.skill_names == []
        assert skill_set.skills == []
        assert len(skill_set) == 0

    def test_init_with_none(self):
        """Test initialization with None."""
        skill_set = SkillSet(None)
        assert skill_set.skill_names == []
        assert skill_set.skills == []

    def test_init_with_skills_dict(self):
        """Test initialization with skills dictionary."""
        skill1 = Skill("skill1", "Desc 1", "Content 1")
        skill2 = Skill("skill2", "Desc 2", "Content 2")
        skills = {"skill1": skill1, "skill2": skill2}
        skill_set = SkillSet(skills)
        assert len(skill_set) == 2
        assert "skill1" in skill_set
        assert "skill2" in skill_set


class TestSkillSetProperties:
    """Test SkillSet property accessors."""

    def test_skill_names_property(self):
        """Test skill_names property returns list of names."""
        skill1 = Skill("skill_a", "Desc", "Content")
        skill2 = Skill("skill_b", "Desc", "Content")
        skill_set = SkillSet({"skill_a": skill1, "skill_b": skill2})
        names = skill_set.skill_names
        assert isinstance(names, list)
        assert set(names) == {"skill_a", "skill_b"}

    def test_skills_property(self):
        """Test skills property returns list of Skill objects."""
        skill1 = Skill("skill1", "Desc", "Content")
        skill2 = Skill("skill2", "Desc", "Content")
        skill_set = SkillSet({"skill1": skill1, "skill2": skill2})
        skills = skill_set.skills
        assert isinstance(skills, list)
        assert len(skills) == 2
        assert skill1 in skills
        assert skill2 in skills


class TestSkillSetQueryMethods:
    """Test SkillSet query and retrieval methods."""

    def test_get_skill_existing(self):
        """Test getting an existing skill."""
        skill = Skill("test_skill", "Description", "Content")
        skill_set = SkillSet({"test_skill": skill})
        retrieved = skill_set.get_skill("test_skill")
        assert retrieved is skill
        assert retrieved.name == "test_skill"

    def test_get_skill_nonexistent(self):
        """Test getting a non-existent skill returns None."""
        skill_set = SkillSet()
        result = skill_set.get_skill("nonexistent")
        assert result is None

    def test_get_skill_content_existing(self):
        """Test getting content of existing skill."""
        content = "This is the skill content"
        skill = Skill("test_skill", "Description", content)
        skill_set = SkillSet({"test_skill": skill})
        retrieved_content = skill_set.get_skill_content("test_skill")
        assert retrieved_content == content

    def test_get_skill_content_nonexistent(self):
        """Test getting content of non-existent skill returns None."""
        skill_set = SkillSet()
        result = skill_set.get_skill_content("nonexistent")
        assert result is None

    def test_has_skill_existing(self):
        """Test has_skill returns True for existing skill."""
        skill = Skill("test_skill", "Desc", "Content")
        skill_set = SkillSet({"test_skill": skill})
        assert skill_set.has_skill("test_skill") is True

    def test_has_skill_nonexistent(self):
        """Test has_skill returns False for non-existent skill."""
        skill_set = SkillSet()
        assert skill_set.has_skill("nonexistent") is False


class TestSkillSetXMLOutput:
    """Test SkillSet XML output generation."""

    def test_to_xml_summary_empty(self):
        """Test XML summary for empty SkillSet."""
        skill_set = SkillSet()
        xml = skill_set.to_xml_summary()
        assert xml == ""

    def test_to_xml_summary_single_skill(self):
        """Test XML summary with single skill."""
        skill = Skill("test_skill", "A test skill", "Content")
        skill_set = SkillSet({"test_skill": skill})
        xml = skill_set.to_xml_summary()
        assert "<skills>" in xml
        assert "</skills>" in xml
        assert "<skill>" in xml
        assert "<name>test_skill</name>" in xml
        assert "<description>A test skill</description>" in xml

    def test_to_xml_summary_multiple_skills(self):
        """Test XML summary with multiple skills."""
        skill1 = Skill("skill1", "First", "Content 1")
        skill2 = Skill("skill2", "Second", "Content 2")
        skill_set = SkillSet({"skill1": skill1, "skill2": skill2})
        xml = skill_set.to_xml_summary()
        assert "<skills>" in xml
        assert "</skills>" in xml
        assert xml.count("<skill>") == 2
        assert "skill1" in xml
        assert "skill2" in xml

    def test_to_xml_summary_with_special_characters(self):
        """Test XML summary with special characters that need escaping."""
        skill = Skill(
            "test&skill",
            "Description with <tags> & \"quotes\"",
            "Content"
        )
        skill_set = SkillSet({"test&skill": skill})
        xml = skill_set.to_xml_summary()
        assert "&amp;" in xml
        assert "&lt;" in xml
        assert "&gt;" in xml
        assert "&quot;" in xml or "&apos;" in xml


class TestSkillSetFormattedContent:
    """Test SkillSet formatted content generation."""

    def test_to_formatted_content_empty(self):
        """Test formatted content for empty SkillSet."""
        skill_set = SkillSet()
        content = skill_set.to_formatted_content()
        assert content == ""

    def test_to_formatted_content_single_skill(self):
        """Test formatted content with single skill."""
        skill = Skill("my_skill", "Desc", "Skill content here")
        skill_set = SkillSet({"my_skill": skill})
        formatted = skill_set.to_formatted_content()
        assert "### Skill: my_skill" in formatted
        assert "Skill content here" in formatted

    def test_to_formatted_content_multiple_skills(self):
        """Test formatted content with multiple skills."""
        skill1 = Skill("skill1", "Desc 1", "Content 1")
        skill2 = Skill("skill2", "Desc 2", "Content 2")
        skill_set = SkillSet({"skill1": skill1, "skill2": skill2})
        formatted = skill_set.to_formatted_content()
        assert "### Skill: skill1" in formatted
        assert "Content 1" in formatted
        assert "### Skill: skill2" in formatted
        assert "Content 2" in formatted
        # Check separator
        assert "\n\n---\n\n" in formatted

    def test_to_formatted_content_separator(self):
        """Test that skills are properly separated."""
        skill1 = Skill("skill1", "Desc", "Content 1")
        skill2 = Skill("skill2", "Desc", "Content 2")
        skill3 = Skill("skill3", "Desc", "Content 3")
        skill_set = SkillSet({
            "skill1": skill1,
            "skill2": skill2,
            "skill3": skill3
        })
        formatted = skill_set.to_formatted_content()
        # Should have 2 separators for 3 skills
        assert formatted.count("\n\n---\n\n") == 2


class TestSkillSetMagicMethods:
    """Test SkillSet magic methods."""

    def test_len_empty(self):
        """Test len() on empty SkillSet."""
        skill_set = SkillSet()
        assert len(skill_set) == 0

    def test_len_with_skills(self):
        """Test len() on SkillSet with skills."""
        skills = {
            "skill1": Skill("skill1", "Desc", "Content"),
            "skill2": Skill("skill2", "Desc", "Content"),
            "skill3": Skill("skill3", "Desc", "Content"),
        }
        skill_set = SkillSet(skills)
        assert len(skill_set) == 3

    def test_contains_true(self):
        """Test 'in' operator with existing skill."""
        skill = Skill("test_skill", "Desc", "Content")
        skill_set = SkillSet({"test_skill": skill})
        assert "test_skill" in skill_set

    def test_contains_false(self):
        """Test 'in' operator with non-existent skill."""
        skill_set = SkillSet()
        assert "nonexistent" not in skill_set

    def test_iteration(self):
        """Test iterating over SkillSet."""
        skill1 = Skill("skill1", "Desc", "Content 1")
        skill2 = Skill("skill2", "Desc", "Content 2")
        skill3 = Skill("skill3", "Desc", "Content 3")
        skill_set = SkillSet({
            "skill1": skill1,
            "skill2": skill2,
            "skill3": skill3
        })
        collected = list(skill_set)
        assert len(collected) == 3
        assert skill1 in collected
        assert skill2 in collected
        assert skill3 in collected

    def test_repr(self):
        """Test repr() output."""
        skill_set = SkillSet({
            "skill1": Skill("skill1", "Desc", "Content"),
            "skill2": Skill("skill2", "Desc", "Content"),
        })
        repr_str = repr(skill_set)
        assert "SkillSet" in repr_str
        assert "skills=2" in repr_str


class TestSkillSetEdgeCases:
    """Test edge cases and special scenarios."""

    def test_skill_set_with_case_sensitive_names(self):
        """Test that skill names are case-sensitive."""
        skill1 = Skill("Skill", "Desc", "Content")
        skill2 = Skill("skill", "Desc", "Content")
        skill_set = SkillSet({"Skill": skill1, "skill": skill2})
        assert len(skill_set) == 2
        assert skill_set.has_skill("Skill") is True
        assert skill_set.has_skill("skill") is True

    def test_skill_set_immutability_of_internal_dict(self):
        """Test that modifying original dict doesn't affect SkillSet."""
        skill1 = Skill("skill1", "Desc", "Content")
        skills_dict = {"skill1": skill1}
        skill_set = SkillSet(skills_dict)
        # Modify original dict
        skills_dict["skill2"] = Skill("skill2", "Desc", "Content")
        # SkillSet should not be affected
        assert len(skill_set) == 1
        assert "skill2" not in skill_set

    def test_skill_set_with_unicode_names(self):
        """Test SkillSet with Unicode skill names."""
        skill1 = Skill("スキル", "Desc", "Content")
        skill2 = Skill("技能", "Desc", "Content")
        skill_set = SkillSet({"スキル": skill1, "技能": skill2})
        assert "スキル" in skill_set
        assert "技能" in skill_set
        assert len(skill_set) == 2

    def test_get_skill_returns_same_instance(self):
        """Test that get_skill returns the same instance."""
        skill = Skill("test", "Desc", "Content")
        skill_set = SkillSet({"test": skill})
        retrieved1 = skill_set.get_skill("test")
        retrieved2 = skill_set.get_skill("test")
        assert retrieved1 is retrieved2
        assert retrieved1 is skill
