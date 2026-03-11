"""
文件服务单元测试
"""

import pytest
from unittest.mock import AsyncMock, Mock
from pathlib import Path

from app.application.services.file import FileService
from app.application.interfaces import IFileStorage, FileMetadata


@pytest.fixture
def mock_storage():
    """Mock文件存储"""
    storage = AsyncMock()
    storage.save_file = AsyncMock()
    storage.get_file = AsyncMock()
    storage.delete_file = AsyncMock()
    storage.list_files = AsyncMock()
    storage.get_file_metadata = AsyncMock()
    return storage


@pytest.fixture
def file_service(mock_storage):
    """创建文件服务实例"""
    return FileService(storage=mock_storage)


@pytest.fixture
def sample_file_metadata():
    """示例文件元数据"""
    return FileMetadata(
        file_id="file_123",
        filename="test.txt",
        file_size=1024,
        content_type="text/plain",
        user_email="user@example.com",
        uploaded_at="2024-01-01T00:00:00"
    )


@pytest.mark.asyncio
class TestFileServiceInitialization:
    """测试文件服务初始化"""

    def test_initialization(self, file_service, mock_storage):
        """测试服务初始化"""
        assert file_service._storage is not None
        assert file_service.ALLOWED_CONTENT_TYPES is not None
        assert file_service.MAX_FILE_SIZE == 5 * 1024 * 1024

    def test_allowed_content_types(self, file_service):
        """测试允许的文件类型"""
        allowed_types = file_service.get_allowed_content_types()
        assert "text/plain" in allowed_types
        assert "application/pdf" in allowed_types
        assert "image/jpeg" in allowed_types
        assert "application/json" in allowed_types

    def test_max_file_size(self, file_service):
        """测试最大文件大小"""
        assert file_service.get_max_file_size() == 5 * 1024 * 1024  # 5MB


@pytest.mark.asyncio
class TestFileServiceUpload:
    """测试文件上传"""

    async def test_upload_file_success(self, file_service, mock_storage, sample_file_metadata):
        """测试成功上传文件"""
        mock_storage.save_file = AsyncMock(return_value=sample_file_metadata)

        result = await file_service.upload_file(
            user_email="user@example.com",
            filename="test.txt",
            file_content=b"Hello, World!",
            content_type="text/plain"
        )

        assert result.file_id == "file_123"
        mock_storage.save_file.assert_called_once()

    async def test_upload_file_unsupported_content_type(self, file_service):
        """测试上传不支持的文件类型"""
        with pytest.raises(ValueError, match="Unsupported content type"):
            await file_service.upload_file(
                user_email="user@example.com",
                filename="test.exe",
                file_content=b"content",
                content_type="application/exe"
            )

    async def test_upload_file_exceeds_size_limit(self, file_service):
        """测试上传超过大小限制的文件"""
        large_content = b"x" * (6 * 1024 * 1024)  # 6MB

        with pytest.raises(ValueError, match="File size.*exceeds limit"):
            await file_service.upload_file(
                user_email="user@example.com",
                filename="large.txt",
                file_content=large_content,
                content_type="text/plain"
            )

    async def test_upload_file_empty_content(self, file_service):
        """测试上传空文件"""
        with pytest.raises(ValueError, match="File content cannot be empty"):
            await file_service.upload_file(
                user_email="user@example.com",
                filename="empty.txt",
                file_content=b"",
                content_type="text/plain"
            )

    async def test_upload_file_with_pdf(self, file_service, mock_storage, sample_file_metadata):
        """测试上传PDF文件"""
        sample_file_metadata.content_type = "application/pdf"
        mock_storage.save_file = AsyncMock(return_value=sample_file_metadata)

        result = await file_service.upload_file(
            user_email="user@example.com",
            filename="document.pdf",
            file_content=b"%PDF-1.4...",
            content_type="application/pdf"
        )

        assert result.content_type == "application/pdf"

    async def test_upload_file_with_image(self, file_service, mock_storage, sample_file_metadata):
        """测试上传图片文件"""
        for image_type in ["image/jpeg", "image/png", "image/gif", "image/webp"]:
            sample_file_metadata.content_type = image_type
            mock_storage.save_file = AsyncMock(return_value=sample_file_metadata)

            result = await file_service.upload_file(
                user_email="user@example.com",
                filename="image.jpg",
                file_content=b"\xff\xd8\xff\xe0",  # JPEG header
                content_type=image_type
            )

            assert result.content_type == image_type

    async def test_upload_file_with_code_file(self, file_service, mock_storage, sample_file_metadata):
        """测试上传代码文件"""
        code_types = [
            "text/x-python",
            "text/x-java-source",
            "text/javascript",
            "text/typescript"
        ]

        for code_type in code_types:
            sample_file_metadata.content_type = code_type
            mock_storage.save_file = AsyncMock(return_value=sample_file_metadata)

            result = await file_service.upload_file(
                user_email="user@example.com",
                filename="code.py",
                file_content=b"print('hello')",
                content_type=code_type
            )

            assert result.content_type == code_type

    async def test_upload_file_at_size_limit(self, file_service, mock_storage, sample_file_metadata):
        """测试上传刚好等于大小限制的文件"""
        max_content = b"x" * (5 * 1024 * 1024)  # Exactly 5MB
        mock_storage.save_file = AsyncMock(return_value=sample_file_metadata)

        result = await file_service.upload_file(
            user_email="user@example.com",
            filename="max.txt",
            file_content=max_content,
            content_type="text/plain"
        )

        mock_storage.save_file.assert_called_once()

    async def test_upload_file_storage_exception(self, file_service, mock_storage):
        """测试上传文件时存储抛出异常"""
        mock_storage.save_file = AsyncMock(
            side_effect=Exception("Storage error")
        )

        with pytest.raises(Exception, match="Storage error"):
            await file_service.upload_file(
                user_email="user@example.com",
                filename="test.txt",
                file_content=b"content",
                content_type="text/plain"
            )


@pytest.mark.asyncio
class TestFileServiceDownload:
    """测试文件下载"""

    async def test_download_file_success(self, file_service, mock_storage):
        """测试成功下载文件"""
        file_content = b"File content here"
        metadata = FileMetadata(
            file_id="file_123",
            filename="test.txt",
            file_size=17,
            content_type="text/plain",
            user_email="user@example.com",
            uploaded_at="2024-01-01T00:00:00"
        )

        mock_storage.get_file = AsyncMock(return_value=(file_content, metadata))

        result = await file_service.download_file(
            file_id="file_123",
            user_email="user@example.com"
        )

        assert result is not None
        content, meta = result
        assert content == file_content
        assert meta.file_id == "file_123"

    async def test_download_file_not_found(self, file_service, mock_storage):
        """测试下载不存在的文件"""
        mock_storage.get_file = AsyncMock(return_value=None)

        result = await file_service.download_file(
            file_id="nonexistent",
            user_email="user@example.com"
        )

        assert result is None

    async def test_download_file_with_different_user(self, file_service, mock_storage):
        """测试下载其他用户的文件"""
        mock_storage.get_file = AsyncMock(return_value=None)

        result = await file_service.download_file(
            file_id="file_123",
            user_email="other@example.com"
        )

        # 存储层应该处理权限验证
        mock_storage.get_file.assert_called_once_with("file_123", "other@example.com")


@pytest.mark.asyncio
class TestFileServiceDelete:
    """测试文件删除"""

    async def test_delete_file_success(self, file_service, mock_storage):
        """测试成功删除文件"""
        mock_storage.delete_file = AsyncMock(return_value=True)

        result = await file_service.delete_file(
            file_id="file_123",
            user_email="user@example.com"
        )

        assert result is True
        mock_storage.delete_file.assert_called_once()

    async def test_delete_file_not_found(self, file_service, mock_storage):
        """测试删除不存在的文件"""
        mock_storage.delete_file = AsyncMock(return_value=False)

        result = await file_service.delete_file(
            file_id="nonexistent",
            user_email="user@example.com"
        )

        assert result is False

    async def test_delete_file_storage_exception(self, file_service, mock_storage):
        """测试删除文件时存储抛出异常"""
        mock_storage.delete_file = AsyncMock(
            side_effect=Exception("Storage error")
        )

        with pytest.raises(Exception, match="Storage error"):
            await file_service.delete_file(
                file_id="file_123",
                user_email="user@example.com"
            )


@pytest.mark.asyncio
class TestFileServiceList:
    """测试文件列表"""

    async def test_list_user_files_success(self, file_service, mock_storage):
        """测试成功列出用户文件"""
        files = [
            FileMetadata(
                file_id="file_1",
                filename="test1.txt",
                file_size=1024,
                content_type="text/plain",
                user_email="user@example.com",
                uploaded_at="2024-01-01T00:00:00"
            ),
            FileMetadata(
                file_id="file_2",
                filename="test2.pdf",
                file_size=2048,
                content_type="application/pdf",
                user_email="user@example.com",
                uploaded_at="2024-01-02T00:00:00"
            )
        ]

        mock_storage.list_files = AsyncMock(return_value=files)

        result = await file_service.list_user_files("user@example.com")

        assert len(result) == 2
        assert result[0].file_id == "file_1"
        assert result[1].file_id == "file_2"

    async def test_list_user_files_empty(self, file_service, mock_storage):
        """测试列出空文件列表"""
        mock_storage.list_files = AsyncMock(return_value=[])

        result = await file_service.list_user_files("user@example.com")

        assert result == []

    async def test_list_user_files_with_multiple_types(self, file_service, mock_storage):
        """测试列出多种类型文件"""
        files = [
            FileMetadata(
                file_id=f"file_{i}",
                filename=f"file_{i}.txt",
                file_size=1024 * i,
                content_type="text/plain",
                user_email="user@example.com",
                uploaded_at="2024-01-01T00:00:00"
            )
            for i in range(1, 11)
        ]

        mock_storage.list_files = AsyncMock(return_value=files)

        result = await file_service.list_user_files("user@example.com")

        assert len(result) == 10


@pytest.mark.asyncio
class TestFileServiceGetInfo:
    """测试获取文件信息"""

    async def test_get_file_info_success(self, file_service, mock_storage):
        """测试成功获取文件信息"""
        metadata = FileMetadata(
            file_id="file_123",
            filename="test.txt",
            file_size=1024,
            content_type="text/plain",
            user_email="user@example.com",
            uploaded_at="2024-01-01T00:00:00"
        )

        mock_storage.get_file_metadata = AsyncMock(return_value=metadata)

        result = await file_service.get_file_info(
            file_id="file_123",
            user_email="user@example.com"
        )

        assert result is not None
        assert result.file_id == "file_123"
        assert result.filename == "test.txt"

    async def test_get_file_info_not_found(self, file_service, mock_storage):
        """测试获取不存在文件的信息"""
        mock_storage.get_file_metadata = AsyncMock(return_value=None)

        result = await file_service.get_file_info(
            file_id="nonexistent",
            user_email="user@example.com"
        )

        assert result is None

    async def test_get_file_info_different_user(self, file_service, mock_storage):
        """测试获取其他用户文件的信息"""
        mock_storage.get_file_metadata = AsyncMock(return_value=None)

        result = await file_service.get_file_info(
            file_id="file_123",
            user_email="other@example.com"
        )

        assert result is None
        mock_storage.get_file_metadata.assert_called_once()


@pytest.mark.asyncio
class TestFileServiceValidation:
    """测试文件验证"""

    async def test_validate_allowed_content_types(self, file_service):
        """测试验证允许的内容类型"""
        allowed = file_service.get_allowed_content_types()

        # 验证一些常见类型
        assert "text/plain" in allowed
        assert "application/pdf" in allowed
        assert "image/jpeg" in allowed
        assert "image/png" in allowed
        assert "application/json" in allowed
        assert "text/markdown" in allowed

    async def test_validate_max_file_size(self, file_service):
        """测试验证最大文件大小"""
        max_size = file_service.get_max_file_size()
        assert max_size == 5 * 1024 * 1024

    async def test_content_types_include_programming_languages(self, file_service):
        """测试内容类型包含编程语言"""
        allowed = file_service.get_allowed_content_types()

        programming_types = [
            "text/x-python",
            "text/x-java-source",
            "text/javascript",
            "text/typescript",
            "text/x-c",
            "text/x-c++",
            "text/x-go",
            "text/x-rust",
        ]

        for ptype in programming_types:
            assert ptype in allowed

    async def test_content_types_include_markup_languages(self, file_service):
        """测试内容类型包含标记语言"""
        allowed = file_service.get_allowed_content_types()

        markup_types = [
            "text/html",
            "text/css",
            "application/xml",
            "text/xml",
            "application/x-yaml",
            "text/yaml",
        ]

        for mtype in markup_types:
            assert mtype in allowed


@pytest.mark.asyncio
class TestFileServiceEdgeCases:
    """测试边界情况"""

    async def test_upload_minimal_file(self, file_service, mock_storage, sample_file_metadata):
        """测试上传最小文件（1字节）"""
        mock_storage.save_file = AsyncMock(return_value=sample_file_metadata)

        result = await file_service.upload_file(
            user_email="user@example.com",
            filename="tiny.txt",
            file_content=b"x",
            content_type="text/plain"
        )

        mock_storage.save_file.assert_called_once()

    async def test_upload_binary_file(self, file_service, mock_storage, sample_file_metadata):
        """测试上传二进制文件"""
        binary_content = bytes(range(256))
        sample_file_metadata.content_type = "application/octet-stream"
        mock_storage.save_file = AsyncMock(return_value=sample_file_metadata)

        result = await file_service.upload_file(
            user_email="user@example.com",
            filename="binary.bin",
            file_content=binary_content,
            content_type="application/octet-stream"
        )

        mock_storage.save_file.assert_called_once()

    async def test_list_files_for_new_user(self, file_service, mock_storage):
        """测试列出新用户的文件（空列表）"""
        mock_storage.list_files = AsyncMock(return_value=[])

        result = await file_service.list_user_files("newuser@example.com")

        assert result == []

    async def test_special_characters_in_filename(self, file_service, mock_storage, sample_file_metadata):
        """测试文件名包含特殊字符"""
        mock_storage.save_file = AsyncMock(return_value=sample_file_metadata)

        await file_service.upload_file(
            user_email="user@example.com",
            filename="file with spaces & symbols!@#.txt",
            file_content=b"content",
            content_type="text/plain"
        )

        # 验证文件名被传递到存储层
        call_args = mock_storage.save_file.call_args
        assert call_args[1]['filename'] == "file with spaces & symbols!@#.txt"


@pytest.mark.asyncio
class TestFileServiceMultipleOperations:
    """测试多个操作"""

    async def test_upload_and_list_files(self, file_service, mock_storage, sample_file_metadata):
        """测试上传并列出文件"""
        mock_storage.save_file = AsyncMock(return_value=sample_file_metadata)

        # 上传多个文件
        for i in range(3):
            await file_service.upload_file(
                user_email="user@example.com",
                filename=f"file{i}.txt",
                file_content=f"content{i}".encode(),
                content_type="text/plain"
            )

        # 列出文件
        files = [
            FileMetadata(
                file_id=f"file_{i}",
                filename=f"file{i}.txt",
                file_size=1024,
                content_type="text/plain",
                user_email="user@example.com",
                uploaded_at="2024-01-01T00:00:00"
            )
            for i in range(3)
        ]
        mock_storage.list_files = AsyncMock(return_value=files)

        result = await file_service.list_user_files("user@example.com")

        assert len(result) == 3

    async def test_upload_download_delete_workflow(self, file_service, mock_storage, sample_file_metadata):
        """测试上传-下载-删除工作流"""
        file_content = b"Test content"

        # 上传
        mock_storage.save_file = AsyncMock(return_value=sample_file_metadata)
        uploaded = await file_service.upload_file(
            user_email="user@example.com",
            filename="test.txt",
            file_content=file_content,
            content_type="text/plain"
        )

        # 下载
        mock_storage.get_file = AsyncMock(return_value=(file_content, uploaded))
        downloaded = await file_service.download_file(
            file_id=uploaded.file_id,
            user_email="user@example.com"
        )

        assert downloaded is not None

        # 删除
        mock_storage.delete_file = AsyncMock(return_value=True)
        deleted = await file_service.delete_file(
            file_id=uploaded.file_id,
            user_email="user@example.com"
        )

        assert deleted is True
