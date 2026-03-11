"""
文件存储服务接口
提供文件上传下载删除和元数据管理
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional, List
from datetime import datetime


class FileMetadata:
    """文件元数据"""

    def __init__(
        self,
        file_id: str,
        filename: str,
        file_path: str,
        file_size: int,
        content_type: str,
        user_email: str,
        upload_time: datetime,
    ):
        self.file_id = file_id
        self.filename = filename
        self.file_path = file_path
        self.file_size = file_size
        self.content_type = content_type
        self.user_email = user_email
        self.upload_time = upload_time

    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "file_id": self.file_id,
            "filename": self.filename,
            "file_path": self.file_path,
            "file_size": self.file_size,
            "content_type": self.content_type,
            "user_email": self.user_email,
            "upload_time": self.upload_time.isoformat(),
        }


class IFileStorage(ABC):
    """文件存储服务接口"""

    @abstractmethod
    async def save_file(
        self,
        user_email: str,
        filename: str,
        file_content: bytes,
        content_type: str,
    ) -> FileMetadata:
        """保存文件"""
        pass

    @abstractmethod
    async def get_file(self, file_id: str, user_email: str) -> Optional[tuple[bytes, FileMetadata]]:
        """获取文件内容和元数据"""
        pass

    @abstractmethod
    async def delete_file(self, file_id: str, user_email: str) -> bool:
        """删除文件"""
        pass

    @abstractmethod
    async def list_files(self, user_email: str) -> List[FileMetadata]:
        """列出用户的所有文件"""
        pass

    @abstractmethod
    async def get_file_metadata(self, file_id: str, user_email: str) -> Optional[FileMetadata]:
        """获取文件元数据"""
        pass
