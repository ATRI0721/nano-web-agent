"""Unit tests for LoadSkillTool class."""

import pytest
from unittest.mock import Mock, MagicMock, patch
from app.ai.tools.skill_loader import LoadSkillTool
from app.ai.skills.skill import Skill
from app.application.schema.message import ToolExecutionMessage


class TestLoadSkillToolProperties:
    """Test LoadSkillTool property accessors."""

    def test_name_property(self):
        """Test name property returns correct value."""
        tool = LoadSkillTool()
        assert tool.name == "load_skill"

    def test_description_property(self):
        """Test description property returns correct value."""
        tool = LoadSkillTool()
        description = tool.description
        assert "Load the complete content of a specific skill" in description
        assert "skill_name" in description

    def test_parameters_property(self):
        """Test parameters property returns correct schema."""
        tool = LoadSkillTool()
        params = tool.parameters
        assert params["type"] == "object"
        assert "skill_name" in params["properties"]
        assert params["properties"]["skill_name"]["type"] == "string"
        assert "skill_name" in params["required"]
        assert params["additionalProperties"] is False


class TestLoadSkillToolExecuteSuccess:
    """Test successful tool execution scenarios."""

    @pytest.fixture
    def mock_skill(self):
        """Create a mock skill."""
        skill = Mock(spec=Skill)
        skill.name = "test_skill"
        skill.description = "A test skill for testing"
        skill.content = "This is the detailed content of the test skill."
        return skill

    @pytest.fixture
    def mock_execution_message(self):
        """Create a mock ToolExecutionMessage."""
        message = Mock(spec=ToolExecutionMessage)
        message.request_id = "test-request-123"
        message.conversation_id = "test-conversation-456"
        message.type = "tool_execution"
        message.timestamp = 1234567890.0
        message.meta = {}
        message.tool_calls = []
        return message

    @pytest.fixture
    def tool_with_mock_factory(self, mock_skill):
        """Create tool with mocked skill_set_factory."""
        tool = LoadSkillTool()
        mock_factory = Mock()
        mock_factory.get_skill.return_value = mock_skill
        tool._skill_set_factory = mock_factory
        return tool

    @pytest.mark.asyncio
    async def test_execute_with_valid_skill(
        self,
        tool_with_mock_factory,
        mock_execution_message,
        mock_skill
    ):
        """Test executing tool with valid skill name."""
        tool = tool_with_mock_factory
        result = await tool.execute(mock_execution_message, skill_name="test_skill")

        assert "# Skill: test_skill" in result
        assert "A test skill for testing" in result
        assert "This is the detailed content of the test skill." in result
        assert "---" in result

    @pytest.mark.asyncio
    async def test_execute_lazy_loads_factory(
        self,
        mock_execution_message,
        mock_skill
    ):
        """Test that factory is lazy loaded on first execute."""
        tool = LoadSkillTool()
        assert tool._skill_set_factory is None

        with patch("app.ai.tools.skill_loader.skill_set_factory") as mock_factory:
            mock_factory.get_skill.return_value = mock_skill
            result = await tool.execute(mock_execution_message, skill_name="test_skill")

            assert tool._skill_set_factory is not None
            assert "test_skill" in result

    @pytest.mark.asyncio
    async def test_execute_with_multiline_content(
        self,
        tool_with_mock_factory,
        mock_execution_message
    ):
        """Test executing with skill that has multiline content."""
        tool = tool_with_mock_factory
        mock_skill = Mock(spec=Skill)
        mock_skill.name = "multiline_skill"
        mock_skill.description = "Skill with multiline content"
        mock_skill.content = "Line 1\nLine 2\nLine 3"
        tool._skill_set_factory.get_skill.return_value = mock_skill

        result = await tool.execute(mock_execution_message, skill_name="multiline_skill")

        assert "Line 1" in result
        assert "Line 2" in result
        assert "Line 3" in result

    @pytest.mark.asyncio
    async def test_execute_with_special_characters(
        self,
        tool_with_mock_factory,
        mock_execution_message
    ):
        """Test executing with skill containing special characters."""
        tool = tool_with_mock_factory
        mock_skill = Mock(spec=Skill)
        mock_skill.name = "special_skill"
        mock_skill.description = "Skill with <special> & characters"
        mock_skill.content = "Content with \"quotes\" and 'apostrophes'"
        tool._skill_set_factory.get_skill.return_value = mock_skill

        result = await tool.execute(mock_execution_message, skill_name="special_skill")

        assert "<special>" in result
        assert "&" in result
        assert "quotes" in result

    @pytest.mark.asyncio
    async def test_execute_with_empty_description(
        self,
        tool_with_mock_factory,
        mock_execution_message
    ):
        """Test executing with skill that has empty description."""
        tool = tool_with_mock_factory
        mock_skill = Mock(spec=Skill)
        mock_skill.name = "no_desc_skill"
        mock_skill.description = ""
        mock_skill.content = "Content here"
        tool._skill_set_factory.get_skill.return_value = mock_skill

        result = await tool.execute(mock_execution_message, skill_name="no_desc_skill")

        assert "# Skill: no_desc_skill" in result
        assert "Content here" in result


class TestLoadSkillToolExecuteNotFound:
    """Test tool execution when skill is not found."""

    @pytest.fixture
    def mock_execution_message(self):
        """Create a mock ToolExecutionMessage."""
        message = Mock(spec=ToolExecutionMessage)
        message.request_id = "test-request"
        message.conversation_id = "test-conversation"
        message.type = "tool_execution"
        message.timestamp = 1234567890.0
        message.meta = {}
        message.tool_calls = []
        return message

    @pytest.mark.asyncio
    async def test_execute_with_nonexistent_skill(self, mock_execution_message):
        """Test executing with non-existent skill name."""
        tool = LoadSkillTool()
        mock_factory = Mock()
        mock_factory.get_skill.return_value = None
        tool._skill_set_factory = mock_factory

        result = await tool.execute(mock_execution_message, skill_name="nonexistent")

        assert "Error:" in result
        assert "Skill 'nonexistent' not found" in result
        assert "Please check the skill name" in result

    @pytest.mark.asyncio
    async def test_execute_with_empty_skill_name(self, mock_execution_message):
        """Test executing with empty skill name."""
        tool = LoadSkillTool()
        mock_factory = Mock()
        mock_factory.get_skill.return_value = None
        tool._skill_set_factory = mock_factory

        result = await tool.execute(mock_execution_message, skill_name="")

        assert "Error:" in result
        assert "not found" in result


class TestLoadSkillToolExecuteErrors:
    """Test tool execution error handling."""

    @pytest.fixture
    def mock_execution_message(self):
        """Create a mock ToolExecutionMessage."""
        message = Mock(spec=ToolExecutionMessage)
        message.request_id = "test-request"
        message.conversation_id = "test-conversation"
        message.type = "tool_execution"
        message.timestamp = 1234567890.0
        message.meta = {}
        message.tool_calls = []
        return message

    @pytest.mark.asyncio
    async def test_execute_with_exception_in_factory(self, mock_execution_message):
        """Test handling of exception from factory.get_skill."""
        tool = LoadSkillTool()
        mock_factory = Mock()
        mock_factory.get_skill.side_effect = Exception("Factory error")
        tool._skill_set_factory = mock_factory

        result = await tool.execute(mock_execution_message, skill_name="test_skill")

        assert "Error:" in result
        assert "Failed to load skill 'test_skill'" in result
        assert "Factory error" in result

    @pytest.mark.asyncio
    async def test_execute_with_none_return_from_factory(self, mock_execution_message):
        """Test handling of None return from factory.get_skill."""
        tool = LoadSkillTool()
        mock_factory = Mock()
        mock_factory.get_skill.return_value = None
        tool._skill_set_factory = mock_factory

        result = await tool.execute(mock_execution_message, skill_name="test_skill")

        assert "Error:" in result
        assert "not found" in result


class TestLoadSkillToolFormatting:
    """Test output formatting."""

    @pytest.fixture
    def mock_execution_message(self):
        """Create a mock ToolExecutionMessage."""
        message = Mock(spec=ToolExecutionMessage)
        message.request_id = "test-request"
        message.conversation_id = "test-conversation"
        message.type = "tool_execution"
        message.timestamp = 1234567890.0
        message.meta = {}
        message.tool_calls = []
        return message

    @pytest.mark.asyncio
    async def test_output_format_structure(self, mock_execution_message):
        """Test that output follows expected format structure."""
        tool = LoadSkillTool()
        mock_skill = Mock(spec=Skill)
        mock_skill.name = "format_test"
        mock_skill.description = "Format test description"
        mock_skill.content = "Format test content"
        mock_factory = Mock()
        mock_factory.get_skill.return_value = mock_skill
        tool._skill_set_factory = mock_factory

        result = await tool.execute(mock_execution_message, skill_name="format_test")

        lines = result.split("\n")
        assert lines[0] == "# Skill: format_test"
        assert lines[1] == "Format test description"
        assert lines[2] == ""
        assert lines[3] == "---"
        assert lines[4] == ""
        assert "Format test content" in result

    @pytest.mark.asyncio
    async def test_output_with_unicode_characters(self, mock_execution_message):
        """Test output with Unicode characters."""
        tool = LoadSkillTool()
        mock_skill = Mock(spec=Skill)
        mock_skill.name = "unicode_test"
        mock_skill.description = "测试描述"
        mock_skill.content = "テスト内容 🌍"
        mock_factory = Mock()
        mock_factory.get_skill.return_value = mock_skill
        tool._skill_set_factory = mock_factory

        result = await tool.execute(mock_execution_message, skill_name="unicode_test")

        assert "测试描述" in result
        assert "テスト内容" in result
        assert "🌍" in result


class TestLoadSkillToolIntegration:
    """Integration tests with skill_set_factory."""

    @pytest.fixture
    def mock_execution_message(self):
        """Create a mock ToolExecutionMessage."""
        message = Mock(spec=ToolExecutionMessage)
        message.request_id = "test-request"
        message.conversation_id = "test-conversation"
        message.type = "tool_execution"
        message.timestamp = 1234567890.0
        message.meta = {}
        message.tool_calls = []
        return message

    @pytest.mark.asyncio
    async def test_lazy_factory_import(self, mock_execution_message):
        """Test that factory is imported on first use."""
        tool = LoadSkillTool()
        assert tool._skill_set_factory is None

        with patch("app.ai.tools.skill_loader.skill_set_factory") as mock_factory:
            mock_skill = Mock(spec=Skill)
            mock_skill.name = "test"
            mock_skill.description = "Test"
            mock_skill.content = "Content"
            mock_factory.get_skill.return_value = mock_skill

            result = await tool.execute(mock_execution_message, skill_name="test")

            # Factory should be cached
            assert tool._skill_set_factory is not None

            # Second call should use cached factory
            mock_factory.get_skill.reset_mock()
            await tool.execute(mock_execution_message, skill_name="test")
            mock_factory.get_skill.assert_called_once_with("test")

    @pytest.mark.asyncio
    async def test_factory_called_with_correct_skill_name(
        self,
        mock_execution_message
    ):
        """Test that factory.get_skill is called with correct argument."""
        tool = LoadSkillTool()
        mock_factory = Mock()
        mock_skill = Mock(spec=Skill)
        mock_skill.name = "requested_skill"
        mock_skill.description = "Description"
        mock_skill.content = "Content"
        mock_factory.get_skill.return_value = mock_skill
        tool._skill_set_factory = mock_factory

        await tool.execute(mock_execution_message, skill_name="requested_skill")

        mock_factory.get_skill.assert_called_once_with("requested_skill")
