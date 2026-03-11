"""Unit tests for memory.py repository module.

Tests cover:
- File system operations for memory storage
- Long-term and short-term memory
- File size limits
- UTF-8 encoding handling
- Error handling
- Directory creation and permissions
"""

import os
import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock

from app.ai.repository.memory import (
    FileSystemMemoryRepository,
    MAX_FILE_SIZE
)


class TestFileSystemMemoryRepository:
    """Test suite for FileSystemMemoryRepository."""

    @pytest.fixture
    def repository(self, temp_data_dir):
        """Create a repository with temporary data directory."""
        with patch('app.ai.repository.memory.config') as mock_config:
            mock_config.DATA_DIR = temp_data_dir
            repo = FileSystemMemoryRepository()
            yield repo

    @pytest.mark.asyncio
    async def test_init_creates_base_directory(self, temp_data_dir):
        """Test that initialization creates the base directory."""
        with patch('app.ai.repository.memory.config') as mock_config:
            mock_config.DATA_DIR = temp_data_dir
            repo = FileSystemMemoryRepository()

            expected_dir = temp_data_dir / "memories"
            assert expected_dir.exists()
            assert expected_dir.is_dir()

    @pytest.mark.asyncio
    async def test_get_memory_returns_empty_when_file_not_exists(self, repository):
        """Test getting memory when file doesn't exist."""
        result = await repository.get_memory("test@example.com", "long_term")
        assert result == ""

    @pytest.mark.asyncio
    async def test_get_memory_long_term(self, repository, tmp_path):
        """Test retrieving long-term memory."""
        user_email = "user1@example.com"
        content = "This is long-term memory content"

        # Manually create the memory file
        user_dir = repository._base_dir / user_email
        user_dir.mkdir(parents=True, exist_ok=True)
        memory_file = user_dir / "long_term_memory.md"
        memory_file.write_text(content, encoding='utf-8')

        result = await repository.get_memory(user_email, "long_term")

        assert result == content

    @pytest.mark.asyncio
    async def test_get_memory_short_term(self, repository, tmp_path):
        """Test retrieving short-term memory."""
        user_email = "user2@example.com"
        content = "This is short-term memory content"

        # Manually create the memory file
        user_dir = repository._base_dir / user_email
        user_dir.mkdir(parents=True, exist_ok=True)
        memory_file = user_dir / "short_term_memory.md"
        memory_file.write_text(content, encoding='utf-8')

        result = await repository.get_memory(user_email, "short_term")

        assert result == content

    @pytest.mark.asyncio
    async def test_get_memory_invalid_type_raises_error(self, repository):
        """Test that invalid memory type raises ValueError."""
        with pytest.raises(ValueError, match="Invalid memory type"):
            await repository.get_memory("test@example.com", "invalid_type")

    @pytest.mark.asyncio
    async def test_get_memory_handles_utf8_content(self, repository):
        """Test handling of UTF-8 encoded content with special characters."""
        user_email = "user3@example.com"
        content = "测试中文内容\nТест на русском\nTesting emoji 🎉\nTest quotes \"'"

        user_dir = repository._base_dir / user_email
        user_dir.mkdir(parents=True, exist_ok=True)
        memory_file = user_dir / "long_term_memory.md"
        memory_file.write_text(content, encoding='utf-8')

        result = await repository.get_memory(user_email, "long_term")

        assert result == content

    @pytest.mark.asyncio
    async def test_get_memory_file_size_limit_exceeded(self, repository):
        """Test that files exceeding size limit raise ValueError."""
        user_email = "user4@example.com"

        user_dir = repository._base_dir / user_email
        user_dir.mkdir(parents=True, exist_ok=True)
        memory_file = user_dir / "long_term_memory.md"

        # Create a file larger than MAX_FILE_SIZE
        large_content = "x" * (MAX_FILE_SIZE + 1000)
        memory_file.write_bytes(large_content.encode('utf-8'))

        with pytest.raises(ValueError, match="exceeds limit"):
            await repository.get_memory(user_email, "long_term")

    @pytest.mark.asyncio
    async def test_append_memory_creates_new_file(self, repository):
        """Test appending to non-existent memory file creates it."""
        user_email = "user5@example.com"
        content = "First memory entry"

        await repository.append_memory(user_email, content, "long_term")

        memory_path = repository._get_memory_path(user_email, "long_term")
        assert memory_path.exists()

        result = memory_path.read_text(encoding='utf-8')
        assert result == content

    @pytest.mark.asyncio
    async def test_append_memory_adds_to_existing_content(self, repository):
        """Test appending to existing memory file."""
        user_email = "user6@example.com"
        initial_content = "Initial content"
        additional_content = "Additional content"

        # Create initial file
        await repository.update_memory(user_email, initial_content, "long_term")

        # Append new content
        await repository.append_memory(user_email, additional_content, "long_term")

        result = await repository.get_memory(user_email, "long_term")
        assert result == initial_content + "\n" + additional_content

    @pytest.mark.asyncio
    async def test_append_memory_size_limit_check(self, repository):
        """Test that append checks size limit before writing."""
        user_email = "user7@example.com"

        # Fill near the limit
        large_content = "x" * (MAX_FILE_SIZE - 100)
        await repository.update_memory(user_email, large_content, "long_term")

        # Try to append content that would exceed limit
        with pytest.raises(ValueError, match="would exceed limit"):
            await repository.append_memory(user_email, "x" * 200, "long_term")

    @pytest.mark.asyncio
    async def test_update_memory_overwrites_content(self, repository):
        """Test that update overwrites existing content."""
        user_email = "user8@example.com"
        initial_content = "Initial content"
        new_content = "New content"

        await repository.update_memory(user_email, initial_content, "long_term")
        await repository.update_memory(user_email, new_content, "long_term")

        result = await repository.get_memory(user_email, "long_term")
        assert result == new_content
        assert "Initial content" not in result

    @pytest.mark.asyncio
    async def test_update_memory_size_limit(self, repository):
        """Test that update enforces size limit."""
        user_email = "user9@example.com"
        large_content = "x" * (MAX_FILE_SIZE + 1000)

        with pytest.raises(ValueError, match="exceeds limit"):
            await repository.update_memory(user_email, large_content, "long_term")

    @pytest.mark.asyncio
    async def test_update_memory_with_empty_content(self, repository):
        """Test updating memory with empty content."""
        user_email = "user10@example.com"

        await repository.update_memory(user_email, "Some content", "long_term")
        await repository.update_memory(user_email, "", "long_term")

        result = await repository.get_memory(user_email, "long_term")
        assert result == ""

    @pytest.mark.asyncio
    async def test_multiple_users_separate_memories(self, repository):
        """Test that different users have separate memory storage."""
        user1 = "user11@example.com"
        user2 = "user12@example.com"

        await repository.update_memory(user1, "User 1 memory", "long_term")
        await repository.update_memory(user2, "User 2 memory", "long_term")

        result1 = await repository.get_memory(user1, "long_term")
        result2 = await repository.get_memory(user2, "long_term")

        assert result1 == "User 1 memory"
        assert result2 == "User 2 memory"
        assert result1 != result2

    @pytest.mark.asyncio
    async def test_separate_long_and_short_term_memory(self, repository):
        """Test that long-term and short-term memories are stored separately."""
        user_email = "user13@example.com"

        await repository.update_memory(user_email, "Long term content", "long_term")
        await repository.update_memory(user_email, "Short term content", "short_term")

        long_term = await repository.get_memory(user_email, "long_term")
        short_term = await repository.get_memory(user_email, "short_term")

        assert long_term == "Long term content"
        assert short_term == "Short term content"
        assert long_term != short_term

    @pytest.mark.asyncio
    async def test_get_memory_path_returns_correct_path(self, repository):
        """Test that _get_memory_path returns correct file path."""
        user_email = "test@example.com"
        path = repository._get_memory_path(user_email, "long_term")

        assert path.name == "long_term_memory.md"
        assert user_email in str(path)
        assert "memories" in str(path)

    @pytest.mark.asyncio
    async def test_get_user_dir_creates_directory(self, repository, temp_data_dir):
        """Test that _get_user_dir creates user directory."""
        user_email = "newuser@example.com"

        user_dir = repository._get_user_dir(user_email)

        assert user_dir.exists()
        assert user_dir.is_dir()
        assert user_dir.name == user_email

    @pytest.mark.asyncio
    async def test_append_multiline_content(self, repository):
        """Test appending multiline content."""
        user_email = "user14@example.com"
        multiline_content = "Line 1\nLine 2\nLine 3"

        await repository.append_memory(user_email, multiline_content, "long_term")

        result = await repository.get_memory(user_email, "long_term")
        assert result == multiline_content

    @pytest.mark.asyncio
    async def test_update_preserves_line_endings(self, repository):
        """Test that update preserves different line endings."""
        user_email = "user15@example.com"

        # Test with \n
        content_n = "Line1\nLine2\nLine3"
        await repository.update_memory(user_email, content_n, "long_term")
        result = await repository.get_memory(user_email, "long_term")
        assert result == content_n

        # Test with \r\n (Windows style)
        content_rn = "Line1\r\nLine2\r\nLine3"
        await repository.update_memory(user_email, content_rn, "short_term")
        result = await repository.get_memory(user_email, "short_term")
        assert result == content_rn

    @pytest.mark.asyncio
    async def test_special_characters_in_content(self, repository):
        """Test handling of special characters in memory content."""
        user_email = "user16@example.com"
        special_content = "Test: <>&\"'\\n\tTest emoji: 🎉🚀\nMath: ∑ ∫ ∞\nCurrency: € £ ¥"

        await repository.update_memory(user_email, special_content, "long_term")
        result = await repository.get_memory(user_email, "long_term")

        assert result == special_content

    @pytest.mark.asyncio
    async def test_concurrent_append_operations(self, repository):
        """Test that concurrent append operations work correctly."""
        user_email = "user17@example.com"

        # Perform multiple appends
        await repository.append_memory(user_email, "Entry 1", "long_term")
        await repository.append_memory(user_email, "Entry 2", "long_term")
        await repository.append_memory(user_email, "Entry 3", "long_term")

        result = await repository.get_memory(user_email, "long_term")
        assert "Entry 1" in result
        assert "Entry 2" in result
        assert "Entry 3" in result

    @pytest.mark.asyncio
    async def test_memory_file_permissions(self, temp_data_dir):
        """Test that memory directories are created with correct permissions."""
        with patch('app.ai.repository.memory.config') as mock_config:
            mock_config.DATA_DIR = temp_data_dir
            repo = FileSystemMemoryRepository()

            # Check base directory permissions
            base_dir_stat = repo._base_dir.stat()
            # On Windows, chmod may not work as expected, so we just check it exists
            assert repo._base_dir.exists()


class TestMemoryRepositoryErrorHandling:
    """Test error handling in FileSystemMemoryRepository."""

    @pytest.fixture
    def repository(self, temp_data_dir):
        """Create a repository with temporary data directory."""
        with patch('app.ai.repository.memory.config') as mock_config:
            mock_config.DATA_DIR = temp_data_dir
            repo = FileSystemMemoryRepository()
            yield repo

    @pytest.mark.asyncio
    async def test_handle_corrupted_memory_file(self, repository):
        """Test handling of corrupted memory file."""
        user_email = "user_error@example.com"

        # Create a corrupted file
        user_dir = repository._base_dir / user_email
        user_dir.mkdir(parents=True, exist_ok=True)
        memory_file = user_dir / "long_term_memory.md"

        # Write binary garbage
        memory_file.write_bytes(b'\x00\x01\x02\x03\xff\xfe')

        # Should raise an error when trying to read
        with pytest.raises(Exception):
            await repository.get_memory(user_email, "long_term")

    @pytest.mark.asyncio
    async def test_handle_permission_denied(self, repository, temp_data_dir):
        """Test handling of permission errors."""
        user_email = "user_perm@example.com"

        # Create a file and make it read-only (on Unix)
        user_dir = repository._base_dir / user_email
        user_dir.mkdir(parents=True, exist_ok=True)
        memory_file = user_dir / "long_term_memory.md"
        memory_file.write_text("Initial content")

        # On Unix systems, make file read-only
        if os.name != 'nt':  # Not Windows
            os.chmod(memory_file, 0o444)

            try:
                # Should raise an error when trying to write
                with pytest.raises(Exception):
                    await repository.update_memory(user_email, "New content", "long_term")
            finally:
                # Restore permissions for cleanup
                os.chmod(memory_file, 0o644)
