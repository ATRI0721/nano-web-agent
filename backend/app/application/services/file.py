"""
文件服务 - 提供文件上传、下载和管理功能
"""

from pathlib import Path
from typing import Optional, List

from app.application.interfaces import IFileStorage, FileMetadata
from app.core.logger import logger


class FileService:
    """文件服务 - 封装文件存储和验证逻辑"""

    ALLOWED_CONTENT_TYPES = {
        "image/jpeg",
        "image/png",
        "image/gif",
        "image/webp",
        "image/svg+xml",
        "application/pdf",
        "text/plain",
        "text/markdown",
        "application/json",
        "text/csv",
        "text/html",
        "text/css",
        "text/javascript",
        "application/javascript",
        "text/typescript",
        "text/x-python",
        "text/x-java-source",
        "text/x-c",
        "text/x-c++",
        "text/x-csharp",
        "text/x-go",
        "text/x-rust",
        "application/x-httpd-php",
        "text/x-ruby",
        "application/x-sh",
        "text/x-shellscript",
        "application/xml",
        "text/xml",
        "application/x-yaml",
        "text/yaml",
        "application/sql",
        "text/x-sql",
        "application/octet-stream",
    }

    MAX_FILE_SIZE = 5 * 1024 * 1024

    def __init__(self, storage: IFileStorage):
        """初始化文件服务"""
        self._storage = storage

    async def upload_file(
        self,
        user_email: str,
        filename: str,
        file_content: bytes,
        content_type: str,
    ) -> FileMetadata:
        """上传文件"""
        if content_type not in self.ALLOWED_CONTENT_TYPES:
            raise ValueError(
                f"Unsupported content type: {content_type}. "
                f"Allowed types: {', '.join(self.ALLOWED_CONTENT_TYPES)}"
            )

        if len(file_content) > self.MAX_FILE_SIZE:
            raise ValueError(
                f"File size {len(file_content)} exceeds limit {self.MAX_FILE_SIZE}"
            )

        if not file_content:
            raise ValueError("File content cannot be empty")

        metadata = await self._storage.save_file(
            user_email=user_email,
            filename=filename,
            file_content=file_content,
            content_type=content_type,
        )

        logger.info(
            f"File uploaded: file_id={metadata.file_id}, "
            f"user_email={user_email}, filename={filename}, "
            f"size={metadata.file_size}"
        )

        return metadata

    async def download_file(
        self, file_id: str, user_email: str
    ) -> Optional[tuple[bytes, FileMetadata]]:
        """下载文件"""
        result = await self._storage.get_file(file_id, user_email)
        if result:
            logger.info(f"File downloaded: file_id={file_id}, user_email={user_email}")
        else:
            logger.warning(f"File not found: file_id={file_id}, user_email={user_email}")
        return result

    async def delete_file(self, file_id: str, user_email: str) -> bool:
        """删除文件"""
        result = await self._storage.delete_file(file_id, user_email)
        if result:
            logger.info(f"File deleted: file_id={file_id}, user_email={user_email}")
        else:
            logger.warning(f"File not found for deletion: file_id={file_id}, user_email={user_email}")
        return result

    async def list_user_files(self, user_email: str) -> List[FileMetadata]:
        """列出用户的所有文件"""
        files = await self._storage.list_files(user_email)
        logger.info(f"Listed {len(files)} files for user_email={user_email}")
        return files

    async def get_file_info(self, file_id: str, user_email: str) -> Optional[FileMetadata]:
        """获取文件信息"""
        metadata = await self._storage.get_file_metadata(file_id, user_email)
        if metadata:
            logger.info(f"File info retrieved: file_id={file_id}, user_email={user_email}")
        else:
            logger.warning(f"File metadata not found: file_id={file_id}, user_email={user_email}")
        return metadata

    def get_allowed_content_types(self) -> set[str]:
        """获取允许的文件类型"""
        return self.ALLOWED_CONTENT_TYPES.copy()

    def get_max_file_size(self) -> int:
        """获取最大文件大小"""
        return self.MAX_FILE_SIZE

    async def extract_file_text(
        self,
        file_id: str,
        user_email: str,
        max_length: int = 10000
    ) -> Optional[str]:
        """
        从文件中提取文本内容，限制返回文字的数量

        Args:
            file_id: 文件ID
            user_email: 用户邮箱
            max_length: 最大返回字符数，默认10000

        Returns:
            文件文本内容，如果超出长度则截断；如果文件不存在或不是文本文件则返回None
        """
        # 首先获取文件信息
        metadata = await self._storage.get_file_metadata(file_id, user_email)
        if not metadata:
            logger.warning(f"File not found for text extraction: file_id={file_id}, user_email={user_email}")
            return None

        # 检查是否是文本文件
        # 对于 application/octet-stream，我们会尝试解码，如果失败则返回 None
        is_text_type = (
            metadata.content_type.startswith("text/") or
            metadata.content_type in {
                "application/json",
                "application/javascript",
                "application/xml",
                "application/x-yaml",
                "application/sql",
            }
        )

        # 对于 application/octet-stream，先检查文件扩展名
        if metadata.content_type == "application/octet-stream":
            text_extensions = {
                '.yml', '.yaml', '.json', '.md', '.markdown', '.txt', '.csv',
                '.html', '.htm', '.css', '.js', '.mjs', '.ts', '.tsx', '.py', '.java',
                '.c', '.cpp', '.cc', '.cxx', '.h', '.hpp', '.cs', '.go', '.rs',
                '.php', '.rb', '.sh', '.xml', '.sql'
            }
            filename_lower = metadata.filename.lower()
            is_text_type = any(filename_lower.endswith(ext) for ext in text_extensions)

        if not is_text_type:
            logger.warning(
                f"File is not a text type: file_id={file_id}, "
                f"content_type={metadata.content_type}"
            )
            return None

        # 获取文件内容
        result = await self._storage.get_file(file_id, user_email)
        if not result:
            logger.warning(f"File content not found: file_id={file_id}, user_email={user_email}")
            return None

        file_content, _ = result

        # 尝试解码文本
        try:
            # 尝试UTF-8解码
            text = file_content.decode('utf-8')
        except UnicodeDecodeError:
            try:
                # 尝试其他常见编码
                text = file_content.decode('gbk')
            except UnicodeDecodeError:
                try:
                    text = file_content.decode('latin-1')
                except Exception as e:
                    logger.error(f"Failed to decode file text: file_id={file_id}, error={e}")
                    return None

        # 限制返回文本长度
        if len(text) > max_length:
            text = text[:max_length]
            logger.info(
                f"Text truncated: file_id={file_id}, original_length={len(text)}, "
                f"returned_length={max_length}"
            )

        logger.info(
            f"Text extracted from file: file_id={file_id}, user_email={user_email}, "
            f"text_length={len(text)}"
        )

        return text
