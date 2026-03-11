"""Unit tests for agent.py repository module.

Tests cover:
- YAML file operations for agent storage
- CRUD operations (Create, Read, Update, Delete)
- User-specific agent storage
- Input validation
- Error handling
- YAML serialization/deserialization
"""

import os
import pytest
import yaml
from pathlib import Path
from unittest.mock import patch

from app.ai.repository.agent import FileSystemAgentRepository


class TestFileSystemAgentRepository:
    """Test suite for FileSystemAgentRepository."""

    @pytest.fixture
    def repository(self, temp_data_dir):
        """Create a repository with temporary data directory."""
        with patch('app.ai.repository.agent.config') as mock_config:
            mock_config.DATA_DIR = temp_data_dir
            repo = FileSystemAgentRepository()
            yield repo

    @pytest.mark.asyncio
    async def test_init_creates_base_directory(self, temp_data_dir):
        """Test that initialization creates the base directory."""
        with patch('app.ai.repository.agent.config') as mock_config:
            mock_config.DATA_DIR = temp_data_dir
            repo = FileSystemAgentRepository()

            expected_dir = temp_data_dir / "agents"
            assert expected_dir.exists()
            assert expected_dir.is_dir()

    @pytest.mark.asyncio
    async def test_save_agent_success(self, repository, sample_agent_config):
        """Test successfully saving an agent configuration."""
        user_email = "user1@example.com"
        agent_name = "test_agent"

        await repository.save_agent(user_email, agent_name, sample_agent_config)

        agent_path = repository._get_agent_path(user_email, agent_name)
        assert agent_path.exists()

        # Verify content
        with open(agent_path, 'r', encoding='utf-8') as f:
            loaded_config = yaml.safe_load(f)

        assert loaded_config == sample_agent_config

    @pytest.mark.asyncio
    async def test_save_agent_creates_user_directory(self, repository, sample_agent_config):
        """Test that saving an agent creates user directory if needed."""
        user_email = "newuser@example.com"
        agent_name = "test_agent"

        await repository.save_agent(user_email, agent_name, sample_agent_config)

        user_dir = repository._get_user_dir(user_email)
        assert user_dir.exists()
        assert user_dir.is_dir()

    @pytest.mark.asyncio
    async def test_save_agent_duplicate_raises_error(self, repository, sample_agent_config):
        """Test that saving duplicate agent raises FileExistsError."""
        user_email = "user2@example.com"
        agent_name = "duplicate_agent"

        await repository.save_agent(user_email, agent_name, sample_agent_config)

        with pytest.raises(FileExistsError, match="already exists"):
            await repository.save_agent(user_email, agent_name, sample_agent_config)

    @pytest.mark.asyncio
    async def test_save_agent_invalid_email(self, repository, sample_agent_config):
        """Test that invalid email raises ValueError."""
        with pytest.raises(ValueError, match="User email must be a non-empty string"):
            await repository.save_agent("", "agent_name", sample_agent_config)

        with pytest.raises(ValueError, match="User email must be a non-empty string"):
            await repository.save_agent(None, "agent_name", sample_agent_config)

    @pytest.mark.asyncio
    async def test_save_agent_invalid_name(self, repository, sample_agent_config):
        """Test that invalid name raises ValueError."""
        with pytest.raises(ValueError, match="Name must be a non-empty string"):
            await repository.save_agent("user@example.com", "", sample_agent_config)

        with pytest.raises(ValueError, match="Name must be a non-empty string"):
            await repository.save_agent("user@example.com", None, sample_agent_config)

    @pytest.mark.asyncio
    async def test_save_agent_invalid_config(self, repository):
        """Test that invalid config raises ValueError."""
        with pytest.raises(ValueError, match="Config must be a dictionary"):
            await repository.save_agent("user@example.com", "agent_name", None)

        with pytest.raises(ValueError, match="Config must be a dictionary"):
            await repository.save_agent("user@example.com", "agent_name", "not_a_dict")

        with pytest.raises(ValueError, match="Config must be a dictionary"):
            await repository.save_agent("user@example.com", "agent_name", [])

    @pytest.mark.asyncio
    async def test_get_agent_success(self, repository, sample_agent_config):
        """Test successfully retrieving an agent configuration."""
        user_email = "user3@example.com"
        agent_name = "get_test_agent"

        # First save an agent
        await repository.save_agent(user_email, agent_name, sample_agent_config)

        # Then retrieve it
        result = await repository.get_agent(user_email, agent_name)

        assert result == sample_agent_config
        assert result["name"] == "test_agent"
        assert result["model"] == "gpt-4"

    @pytest.mark.asyncio
    async def test_get_agent_not_found_returns_none(self, repository):
        """Test that getting non-existent agent returns None."""
        result = await repository.get_agent("nonexistent@example.com", "nonexistent_agent")

        assert result is None

    @pytest.mark.asyncio
    async def test_get_agent_invalid_email(self, repository):
        """Test that invalid email raises ValueError."""
        with pytest.raises(ValueError, match="User email must be a non-empty string"):
            await repository.get_agent("", "agent_name")

    @pytest.mark.asyncio
    async def test_get_agent_invalid_name(self, repository):
        """Test that invalid name raises ValueError."""
        with pytest.raises(ValueError, match="Name must be a non-empty string"):
            await repository.get_agent("user@example.com", "")

    @pytest.mark.asyncio
    async def test_list_agents_empty(self, repository):
        """Test listing agents when none exist."""
        result = await repository.list_agents("user4@example.com")

        assert result == []

    @pytest.mark.asyncio
    async def test_list_agents_multiple(self, repository, sample_agent_config):
        """Test listing multiple agents."""
        user_email = "user5@example.com"

        # Save multiple agents
        await repository.save_agent(user_email, "agent1", {**sample_agent_config, "name": "agent1"})
        await repository.save_agent(user_email, "agent2", {**sample_agent_config, "name": "agent2"})
        await repository.save_agent(user_email, "agent3", {**sample_agent_config, "name": "agent3"})

        result = await repository.list_agents(user_email)

        assert len(result) == 3
        assert any(a["name"] == "agent1" for a in result)
        assert any(a["name"] == "agent2" for a in result)
        assert any(a["name"] == "agent3" for a in result)

    @pytest.mark.asyncio
    async def test_list_agents_isolated_by_user(self, repository, sample_agent_config):
        """Test that agents are isolated by user."""
        user1 = "user6a@example.com"
        user2 = "user6b@example.com"

        await repository.save_agent(user1, "agent1", {**sample_agent_config, "name": "agent1"})
        await repository.save_agent(user2, "agent2", {**sample_agent_config, "name": "agent2"})

        list1 = await repository.list_agents(user1)
        list2 = await repository.list_agents(user2)

        assert len(list1) == 1
        assert len(list2) == 1
        assert list1[0]["name"] == "agent1"
        assert list2[0]["name"] == "agent2"

    @pytest.mark.asyncio
    async def test_list_agents_invalid_email(self, repository):
        """Test that invalid email raises ValueError when listing."""
        with pytest.raises(ValueError, match="User email must be a non-empty string"):
            await repository.list_agents("")

    @pytest.mark.asyncio
    async def test_delete_agent_success(self, repository, sample_agent_config):
        """Test successfully deleting an agent."""
        user_email = "user7@example.com"
        agent_name = "delete_agent"

        # Save an agent first
        await repository.save_agent(user_email, agent_name, sample_agent_config)
        agent_path = repository._get_agent_path(user_email, agent_name)
        assert agent_path.exists()

        # Delete it
        result = await repository.delete_agent(user_email, agent_name)

        assert result is True
        assert not agent_path.exists()

    @pytest.mark.asyncio
    async def test_delete_agent_not_found_returns_false(self, repository):
        """Test that deleting non-existent agent returns False."""
        result = await repository.delete_agent("nonexistent@example.com", "nonexistent_agent")

        assert result is False

    @pytest.mark.asyncio
    async def test_delete_agent_invalid_email(self, repository):
        """Test that invalid email raises ValueError."""
        with pytest.raises(ValueError, match="User email must be a non-empty string"):
            await repository.delete_agent("", "agent_name")

    @pytest.mark.asyncio
    async def test_delete_agent_invalid_name(self, repository):
        """Test that invalid name raises ValueError."""
        with pytest.raises(ValueError, match="Name must be a non-empty string"):
            await repository.delete_agent("user@example.com", "")

    @pytest.mark.asyncio
    async def test_update_agent_success(self, repository, sample_agent_config):
        """Test successfully updating an agent."""
        user_email = "user8@example.com"
        agent_name = "update_agent"

        # Save initial version
        await repository.save_agent(user_email, agent_name, sample_agent_config)

        # Update with new config
        updated_config = {**sample_agent_config, "temperature": 0.9, "max_tokens": 4000}
        result = await repository.update_agent(user_email, agent_name, updated_config)

        assert result is True

        # Verify the update
        retrieved = await repository.get_agent(user_email, agent_name)
        assert retrieved["temperature"] == 0.9
        assert retrieved["max_tokens"] == 4000

    @pytest.mark.asyncio
    async def test_update_agent_not_found_returns_false(self, repository, sample_agent_config):
        """Test that updating non-existent agent returns False."""
        result = await repository.update_agent(
            "nonexistent@example.com",
            "nonexistent_agent",
            sample_agent_config
        )

        assert result is False

    @pytest.mark.asyncio
    async def test_update_agent_invalid_email(self, repository, sample_agent_config):
        """Test that invalid email raises ValueError."""
        with pytest.raises(ValueError, match="User email must be a non-empty string"):
            await repository.update_agent("", "agent_name", sample_agent_config)

    @pytest.mark.asyncio
    async def test_update_agent_invalid_name(self, repository, sample_agent_config):
        """Test that invalid name raises ValueError."""
        with pytest.raises(ValueError, match="Name must be a non-empty string"):
            await repository.update_agent("user@example.com", "", sample_agent_config)

    @pytest.mark.asyncio
    async def test_update_agent_invalid_config(self, repository):
        """Test that invalid config raises ValueError."""
        with pytest.raises(ValueError, match="Config must be a dictionary"):
            await repository.update_agent("user@example.com", "agent_name", None)

    @pytest.mark.asyncio
    async def test_yaml_serialization_with_special_characters(self, repository):
        """Test YAML serialization with special characters."""
        user_email = "user9@example.com"
        agent_name = "special_chars_agent"

        config = {
            "name": agent_name,
            "description": "Test with 特殊字符 and 中文",
            "system_prompt": "Prompt with emoji 🎉 and quotes \"' and symbols <>&",
            "model": "gpt-4"
        }

        await repository.save_agent(user_email, agent_name, config)
        result = await repository.get_agent(user_email, agent_name)

        assert result["description"] == config["description"]
        assert result["system_prompt"] == config["system_prompt"]

    @pytest.mark.asyncio
    async def test_yaml_serialization_with_complex_data(self, repository):
        """Test YAML serialization with complex nested data."""
        user_email = "user10@example.com"
        agent_name = "complex_agent"

        config = {
            "name": agent_name,
            "nested": {
                "level1": {
                    "level2": {
                        "value": "deep"
                    }
                }
            },
            "list": [1, 2, 3, "four", {"five": 5}],
            "tools": ["tool1", "tool2"],
            "settings": {
                "temperature": 0.7,
                "max_tokens": 2000,
                "top_p": 0.9
            }
        }

        await repository.save_agent(user_email, agent_name, config)
        result = await repository.get_agent(user_email, agent_name)

        assert result == config
        assert result["nested"]["level1"]["level2"]["value"] == "deep"
        assert result["list"][4]["five"] == 5

    @pytest.mark.asyncio
    async def test_agent_file_naming(self, repository, sample_agent_config):
        """Test that agent files are named correctly."""
        user_email = "user11@example.com"
        agent_name = "test_agent"

        await repository.save_agent(user_email, agent_name, sample_agent_config)

        agent_path = repository._get_agent_path(user_email, agent_name)
        assert agent_path.name == "test_agent.yaml"
        assert agent_path.suffix == ".yaml"

    @pytest.mark.asyncio
    async def test_list_agents_ignores_non_yaml_files(self, repository, temp_data_dir):
        """Test that list_agents ignores non-YAML files."""
        user_email = "user12@example.com"
        user_dir = repository._get_user_dir(user_email)

        # Create various files
        (user_dir / "agent1.yaml").write_text("name: agent1")
        (user_dir / "agent2.yaml").write_text("name: agent2")
        (user_dir / "readme.txt").write_text("Not a YAML file")
        (user_dir / ".hidden").write_text("Hidden file")

        result = await repository.list_agents(user_email)

        assert len(result) == 2
        assert all("name" in agent for agent in result)

    @pytest.mark.asyncio
    async def test_handle_corrupted_yaml_file(self, repository, temp_data_dir):
        """Test handling of corrupted YAML file during list."""
        user_email = "user13@example.com"
        user_dir = repository._get_user_dir(user_email)

        # Create a valid agent
        (user_dir / "agent1.yaml").write_text("name: agent1")

        # Create a corrupted YAML file
        (user_dir / "corrupted.yaml").write_text("invalid: yaml: content: [")

        result = await repository.list_agents(user_email)

        # Should return only the valid agent
        assert len(result) == 1
        assert result[0]["name"] == "agent1"

    @pytest.mark.asyncio
    async def test_get_agent_path_returns_correct_path(self, repository):
        """Test that _get_agent_path returns correct file path."""
        user_email = "test@example.com"
        agent_name = "test_agent"

        path = repository._get_agent_path(user_email, agent_name)

        assert path.name == "test_agent.yaml"
        assert user_email in str(path)
        assert "agents" in str(path)

    @pytest.mark.asyncio
    async def test_get_user_dir_creates_directory(self, repository, temp_data_dir):
        """Test that _get_user_dir creates user directory."""
        user_email = "newuser@example.com"

        user_dir = repository._get_user_dir(user_email)

        assert user_dir.exists()
        assert user_dir.is_dir()
        assert user_dir.name == user_email


class TestAgentRepositoryCRUDOperations:
    """Test complete CRUD operations."""

    @pytest.fixture
    def repository(self, temp_data_dir):
        """Create a repository with temporary data directory."""
        with patch('app.ai.repository.agent.config') as mock_config:
            mock_config.DATA_DIR = temp_data_dir
            repo = FileSystemAgentRepository()
            yield repo

    @pytest.mark.asyncio
    async def test_full_crud_cycle(self, repository, sample_agent_config):
        """Test complete Create-Read-Update-Delete cycle."""
        user_email = "crud@example.com"
        agent_name = "crud_agent"

        # Create
        await repository.save_agent(user_email, agent_name, sample_agent_config)
        created = await repository.get_agent(user_email, agent_name)
        assert created is not None

        # Read
        retrieved = await repository.get_agent(user_email, agent_name)
        assert retrieved == sample_agent_config

        # List
        list_result = await repository.list_agents(user_email)
        assert len(list_result) == 1
        assert list_result[0]["name"] == "test_agent"

        # Update
        updated_config = {**sample_agent_config, "temperature": 0.95}
        update_result = await repository.update_agent(user_email, agent_name, updated_config)
        assert update_result is True

        updated = await repository.get_agent(user_email, agent_name)
        assert updated["temperature"] == 0.95

        # Delete
        delete_result = await repository.delete_agent(user_email, agent_name)
        assert delete_result is True

        # Verify deletion
        deleted = await repository.get_agent(user_email, agent_name)
        assert deleted is None

        empty_list = await repository.list_agents(user_email)
        assert len(empty_list) == 0
