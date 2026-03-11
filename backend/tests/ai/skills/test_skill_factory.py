"""Unit tests for SkillSetFactory class."""

import pytest
from pathlib import Path
from app.ai.skills.skill_factory import SkillSetFactory
from app.ai.skills.skill import Skill
from app.ai.skills.skill_set import SkillSet


@pytest.fixture
def temp_skills_dir(tmp_path):
    """Create a temporary skills directory structure."""
    # Create skill1 directory with SKILL.md
    skill1_dir = tmp_path / "skill1"
    skill1_dir.mkdir()
    (skill1_dir / "SKILL.md").write_text("""---
description: First skill
version: 1.0
---
This is the content of skill 1.
""", encoding="utf-8")

    # Create skill2 directory with SKILL.md
    skill2_dir = tmp_path / "skill2"
    skill2_dir.mkdir()
    (skill2_dir / "SKILL.md").write_text("""---
description: Second skill
author: test
---
Content of skill 2.
""", encoding="utf-8")

    # Create skill3 without frontmatter
    skill3_dir = tmp_path / "skill3"
    skill3_dir.mkdir()
    (skill3_dir / "SKILL.md").write_text("Content without frontmatter", encoding="utf-8")

    # Create a directory without SKILL.md (should be ignored)
    empty_dir = tmp_path / "empty_skill"
    empty_dir.mkdir()

    # Create a file (not directory, should be ignored)
    (tmp_path / "not_a_dir.md").write_text("This should be ignored", encoding="utf-8")

    return tmp_path


@pytest.fixture
def factory_with_temp_dir(temp_skills_dir):
    """Create a factory with temporary skills directory."""
    return SkillSetFactory(skills_dir=temp_skills_dir)


class TestSkillSetFactoryInitialization:
    """Test SkillSetFactory initialization."""

    def test_init_with_default_directory(self):
        """Test initialization with default directory."""
        factory = SkillSetFactory()
        assert factory._skills_dir is not None
        assert isinstance(factory._skills_dir, Path)

    def test_init_with_path_object(self):
        """Test initialization with Path object."""
        test_dir = Path("/test/path")
        factory = SkillSetFactory(skills_dir=test_dir)
        assert factory._skills_dir == test_dir

    def test_init_with_string_path(self, tmp_path):
        """Test initialization with string path."""
        factory = SkillSetFactory(skills_dir=str(tmp_path))
        assert factory._skills_dir == tmp_path

    def test_init_with_nonexistent_directory(self):
        """Test initialization with non-existent directory."""
        factory = SkillSetFactory(skills_dir=Path("/nonexistent/path"))
        assert factory.list_skills() == []

    def test_init_loads_skills(self, factory_with_temp_dir):
        """Test that initialization loads skills from directory."""
        factory = factory_with_temp_dir
        skills = factory.list_skills()
        assert "skill1" in skills
        assert "skill2" in skills
        assert "skill3" in skills
        assert len(skills) == 3


class TestSkillSetFactoryCreate:
    """Test SkillSetFactory.create method."""

    def test_create_empty_skillset(self, factory_with_temp_dir):
        """Test creating SkillSet with no skills."""
        factory = factory_with_temp_dir
        skill_set = factory.create([])
        assert isinstance(skill_set, SkillSet)
        assert len(skill_set) == 0

    def test_create_single_skill(self, factory_with_temp_dir):
        """Test creating SkillSet with single skill."""
        factory = factory_with_temp_dir
        skill_set = factory.create(["skill1"])
        assert len(skill_set) == 1
        assert skill_set.has_skill("skill1")

    def test_create_multiple_skills(self, factory_with_temp_dir):
        """Test creating SkillSet with multiple skills."""
        factory = factory_with_temp_dir
        skill_set = factory.create(["skill1", "skill2"])
        assert len(skill_set) == 2
        assert skill_set.has_skill("skill1")
        assert skill_set.has_skill("skill2")

    def test_create_non_strict_mode_ignores_missing(self, factory_with_temp_dir):
        """Test non-strict mode ignores missing skills."""
        factory = factory_with_temp_dir
        skill_set = factory.create(["skill1", "nonexistent"])
        assert len(skill_set) == 1
        assert skill_set.has_skill("skill1")
        assert not skill_set.has_skill("nonexistent")

    def test_create_strict_mode_raises_on_missing(self, factory_with_temp_dir):
        """Test strict mode raises ValueError for missing skills."""
        factory = factory_with_temp_dir
        with pytest.raises(ValueError, match="Skill 'nonexistent' not found"):
            factory.create(["skill1", "nonexistent"], strict=True)

    def test_create_with_duplicate_names(self, factory_with_temp_dir):
        """Test creating with duplicate skill names."""
        factory = factory_with_temp_dir
        skill_set = factory.create(["skill1", "skill1"])
        # Should only have one instance
        assert len(skill_set) == 1

    def test_create_all_available_skills(self, factory_with_temp_dir):
        """Test creating SkillSet with all available skills."""
        factory = factory_with_temp_dir
        all_skills = factory.list_skills()
        skill_set = factory.create(all_skills)
        assert len(skill_set) == len(all_skills)


class TestSkillSetFactoryGetSkill:
    """Test SkillSetFactory.get_skill method."""

    def test_get_skill_existing(self, factory_with_temp_dir):
        """Test getting an existing skill."""
        factory = factory_with_temp_dir
        skill = factory.get_skill("skill1")
        assert skill is not None
        assert isinstance(skill, Skill)
        assert skill.name == "skill1"

    def test_get_skill_nonexistent(self, factory_with_temp_dir):
        """Test getting a non-existent skill returns None."""
        factory = factory_with_temp_dir
        skill = factory.get_skill("nonexistent")
        assert skill is None

    def test_get_skill_has_correct_metadata(self, factory_with_temp_dir):
        """Test that retrieved skill has correct metadata."""
        factory = factory_with_temp_dir
        skill = factory.get_skill("skill1")
        assert skill is not None
        assert skill.description == "First skill"
        assert skill.metadata.get("version") == "1.0"

    def test_get_skill_without_frontmatter(self, factory_with_temp_dir):
        """Test getting skill that has no frontmatter."""
        factory = factory_with_temp_dir
        skill = factory.get_skill("skill3")
        assert skill is not None
        assert skill.description == ""
        assert skill.metadata == {}


class TestSkillSetFactoryListSkills:
    """Test SkillSetFactory.list_skills method."""

    def test_list_skills_returns_list(self, factory_with_temp_dir):
        """Test that list_skills returns a list."""
        factory = factory_with_temp_dir
        skills = factory.list_skills()
        assert isinstance(skills, list)

    def test_list_skills_content(self, factory_with_temp_dir):
        """Test that list_skills returns correct skill names."""
        factory = factory_with_temp_dir
        skills = factory.list_skills()
        assert "skill1" in skills
        assert "skill2" in skills
        assert "skill3" in skills

    def test_list_skills_empty_factory(self):
        """Test listing skills from empty directory."""
        import tempfile
        with tempfile.TemporaryDirectory() as tmpdir:
            factory = SkillSetFactory(skills_dir=Path(tmpdir))
            skills = factory.list_skills()
            assert skills == []


class TestSkillSetFactoryFrontmatterParsing:
    """Test YAML frontmatter parsing."""

    def test_parse_frontmatter_with_valid_yaml(self, factory_with_temp_dir):
        """Test parsing valid YAML frontmatter."""
        factory = factory_with_temp_dir
        content = """---
description: Test skill
version: 1.0
author: test
tags:
  - tag1
  - tag2
---
Content here"""
        metadata, content_without = factory._parse_frontmatter(content)
        assert metadata["description"] == "Test skill"
        assert metadata["version"] == 1.0
        assert metadata["author"] == "test"
        assert metadata["tags"] == ["tag1", "tag2"]
        assert content_without == "Content here"

    def test_parse_frontmatter_without_frontmatter(self, factory_with_temp_dir):
        """Test parsing content without frontmatter."""
        factory = factory_with_temp_dir
        content = "Just content without frontmatter"
        metadata, content_without = factory._parse_frontmatter(content)
        assert metadata == {}
        assert content_without == content

    def test_parse_frontmatter_empty_string(self, factory_with_temp_dir):
        """Test parsing empty string."""
        factory = factory_with_temp_dir
        metadata, content_without = factory._parse_frontmatter("")
        assert metadata == {}
        assert content_without == ""

    def test_parse_frontmatter_invalid_yaml(self, factory_with_temp_dir):
        """Test parsing with invalid YAML."""
        factory = factory_with_temp_dir
        content = """---
description: [invalid
---
Content"""
        metadata, content_without = factory._parse_frontmatter(content)
        # Should return empty metadata on error
        assert metadata == {}
        # Should return original content
        assert content_without == content

    def test_parse_frontmatter_with_no_closing_marker(self, factory_with_temp_dir):
        """Test parsing with opening but no closing marker."""
        factory = factory_with_temp_dir
        content = """---
description: Test
Content without closing marker"""
        metadata, content_without = factory._parse_frontmatter(content)
        assert metadata == {}
        assert content_without == content

    def test_parse_frontmatter_empty_yaml(self, factory_with_temp_dir):
        """Test parsing with empty YAML section."""
        factory = factory_with_temp_dir
        content = """---
---
Content after empty frontmatter"""
        metadata, content_without = factory._parse_frontmatter(content)
        assert metadata == {}
        assert content_without == "Content after empty frontmatter"


class TestSkillSetFactoryFileLoading:
    """Test file loading functionality."""

    def test_load_skill_from_file_success(self, factory_with_temp_dir, tmp_path):
        """Test successful skill file loading."""
        factory = factory_with_temp_dir
        # Create a test skill file
        skill_file = tmp_path / "test_skill" / "SKILL.md"
        skill_file.parent.mkdir(parents=True, exist_ok=True)
        skill_file.write_text("""---
description: Test
---
Content""", encoding="utf-8")

        skill = factory._load_skill_from_file(skill_file, "test_skill")
        assert skill is not None
        assert skill.name == "test_skill"
        assert skill.description == "Test"

    def test_load_skill_from_nonexistent_file(self, factory_with_temp_dir, tmp_path):
        """Test loading from non-existent file."""
        factory = factory_with_temp_dir
        nonexistent = tmp_path / "nonexistent" / "SKILL.md"
        skill = factory._load_skill_from_file(nonexistent, "test")
        assert skill is None

    def test_load_skill_with_invalid_encoding(self, factory_with_temp_dir, tmp_path, monkeypatch):
        """Test handling of file encoding errors."""
        factory = factory_with_temp_dir
        skill_file = tmp_path / "test" / "SKILL.md"
        skill_file.parent.mkdir(parents=True, exist_ok=True)

        # Mock read_text to raise encoding error
        def mock_read_text(*args, **kwargs):
            raise UnicodeDecodeError("utf-8", b"", 0, 1, "Invalid encoding")

        skill_file.write_text("test", encoding="utf-8")
        monkeypatch.setattr(Path, "read_text", mock_read_text)

        skill = factory._load_skill_from_file(skill_file, "test")
        assert skill is None

    def test_load_all_skills_from_directory(self, factory_with_temp_dir):
        """Test loading all skills from directory."""
        factory = factory_with_temp_dir
        skills = factory._load_all_skills()
        assert isinstance(skills, dict)
        assert len(skills) == 3  # skill1, skill2, skill3 (empty_dir ignored)
        assert "skill1" in skills
        assert "skill2" in skills
        assert "skill3" in skills

    def test_load_all_skills_from_nonexistent_directory(self):
        """Test loading from non-existent directory."""
        factory = SkillSetFactory(skills_dir=Path("/nonexistent"))
        skills = factory._load_all_skills()
        assert skills == {}


class TestSkillSetFactoryEdgeCases:
    """Test edge cases and special scenarios."""

    def test_factory_with_unicode_skill_name(self, tmp_path):
        """Test factory with Unicode skill name."""
        skill_dir = tmp_path / "スキル"
        skill_dir.mkdir()
        (skill_dir / "SKILL.md").write_text("---\ndescription: テスト\n---\n内容", encoding="utf-8")

        factory = SkillSetFactory(skills_dir=tmp_path)
        skill = factory.get_skill("スキル")
        assert skill is not None
        assert skill.name == "スキル"

    def test_factory_with_multiline_description(self, tmp_path):
        """Test skill with multiline description."""
        skill_dir = tmp_path / "test"
        skill_dir.mkdir()
        (skill_dir / "SKILL.md").write_text("""---
description: |
  This is a
  multiline description
---
Content""", encoding="utf-8")

        factory = SkillSetFactory(skills_dir=tmp_path)
        skill = factory.get_skill("test")
        assert skill is not None
        assert "multiline" in skill.description

    def test_factory_with_special_characters_in_content(self, tmp_path):
        """Test skill with special characters in content."""
        skill_dir = tmp_path / "special"
        skill_dir.mkdir()
        content = """---
description: Test
---
Content with <tags> & "quotes" and 'apostrophes'"""
        (skill_dir / "SKILL.md").write_text(content, encoding="utf-8")

        factory = SkillSetFactory(skills_dir=tmp_path)
        skill = factory.get_skill("special")
        assert skill is not None
        assert "<tags>" in skill.content
        assert "&" in skill.content

    def test_factory_preserves_content_formatting(self, tmp_path):
        """Test that factory preserves content formatting."""
        skill_dir = tmp_path / "formatted"
        skill_dir.mkdir()
        content = """---
description: Formatted skill
---
# Heading

## Subheading

- List item 1
- List item 2

**Bold** and *italic*

```
code block
```
"""
        (skill_dir / "SKILL.md").write_text(content, encoding="utf-8")

        factory = SkillSetFactory(skills_dir=tmp_path)
        skill = factory.get_skill("formatted")
        assert skill is not None
        assert "# Heading" in skill.content
        assert "**Bold**" in skill.content

    def test_factory_with_empty_skill_file(self, tmp_path):
        """Test handling of empty skill file."""
        skill_dir = tmp_path / "empty"
        skill_dir.mkdir()
        (skill_dir / "SKILL.md").write_text("", encoding="utf-8")

        factory = SkillSetFactory(skills_dir=tmp_path)
        skill = factory.get_skill("empty")
        # Empty content should still create a skill
        # but the Skill class validates content is not empty
        # so this should return None
        assert skill is None
