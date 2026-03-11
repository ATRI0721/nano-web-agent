"""
Local File System Storage Implementation

基于本地文件系统的文件存储实现
"""

import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional, List

from app.application.interfaces import IFileStorage, FileMetadata
from app.core.config import config
from app.core.logger import logger


class LocalFileStorage(IFileStorage):
    """
    本地文件系统存储实现

    职责:
    - 提供基于本地文件系统的文件存储
    - 按用户隔离文件存储
    - 自动生成唯一文件 ID
    - 提供文件元数据持久化

    注意:
    - 文件存储路径: {DATA_DIR}/files/{user_email}/{file_id}.{ext}
    - 元数据存储路径: {DATA_DIR}/files/metadata/{user_email}/{file_id}.json
    """

    def __init__(self):
        """初始化本地文件存储"""
        self._base_dir = config.DATA_DIR / "files"
        self._metadata_dir = self._base_dir / "metadata"
        self._base_dir.mkdir(parents=True, exist_ok=True)
        self._metadata_dir.mkdir(parents=True, exist_ok=True)

    def _get_user_dir(self, user_email: str) -> Path:
        """获取用户文件存储目录"""
        user_dir = self._base_dir / user_email
        user_dir.mkdir(parents=True, exist_ok=True)
        return user_dir

    def _get_metadata_dir(self, user_email: str) -> Path:
        """获取用户元数据存储目录"""
        metadata_dir = self._metadata_dir / user_email
        metadata_dir.mkdir(parents=True, exist_ok=True)
        return metadata_dir

    def _get_file_path(self, user_email: str, file_id: str, extension: str) -> Path:
        """获取文件存储路径"""
        user_dir = self._get_user_dir(user_email)
        return user_dir / f"{file_id}{extension}"

    def _get_metadata_path(self, user_email: str, file_id: str) -> Path:
        """获取元数据存储路径"""
        metadata_dir = self._get_metadata_dir(user_email)
        return metadata_dir / f"{file_id}.json"

    def _get_file_extension(self, filename: str) -> str:
        """获取文件扩展名"""
        ext = Path(filename).suffix
        return ext if ext else ""

    async def save_file(
        self,
        user_email: str,
        filename: str,
        file_content: bytes,
        content_type: str,
    ) -> FileMetadata:
        """保存文件"""
        file_id = str(uuid.uuid4())
        extension = self._get_file_extension(filename)
        file_path = self._get_file_path(user_email, file_id, extension)

        # 检查文件是否已存在
        if file_path.exists():
            raise FileExistsError(f"File '{file_id}' already exists for user '{user_email}'")

        try:
            # 保存文件内容
            with open(file_path, "wb") as f:
                f.write(file_content)

            # 创建文件元数据
            metadata = FileMetadata(
                file_id=file_id,
                filename=filename,
                file_path=str(file_path),
                file_size=len(file_content),
                content_type=content_type,
                user_email=user_email,
                upload_time=datetime.utcnow(),
            )

            # 保存元数据
            await self._save_metadata(metadata)

            logger.info(
                f"Saved file '{file_id}' for user '{user_email}', "
                f"filename='{filename}', size={metadata.file_size}"
            )
            return metadata

        except Exception as e:
            # 清理已保存的文件
            if file_path.exists():
                file_path.unlink()
            logger.error(f"Failed to save file '{file_id}': {e}")
            raise

    async def get_file(
        self, file_id: str, user_email: str
    ) -> Optional[tuple[bytes, FileMetadata]]:
        """获取文件内容"""
        metadata = await self.get_file_metadata(file_id, user_email)
        if not metadata:
            return None

        file_path = Path(metadata.file_path)
        if not file_path.exists():
            logger.warning(f"File not found at path: {file_path}")
            return None

        try:
            with open(file_path, "rb") as f:
                content = f.read()
            return (content, metadata)
        except Exception as e:
            logger.error(f"Failed to read file '{file_id}': {e}")
            raise

    async def delete_file(self, file_id: str, user_email: str) -> bool:
        """删除文件"""
        metadata = await self.get_file_metadata(file_id, user_email)
        if not metadata:
            return False

        try:
            # 删除文件
            file_path = Path(metadata.file_path)
            if file_path.exists():
                file_path.unlink()

            # 删除元数据
            metadata_path = self._get_metadata_path(user_email, file_id)
            if metadata_path.exists():
                metadata_path.unlink()

            logger.info(f"Deleted file '{file_id}' for user '{user_email}'")
            return True

        except Exception as e:
            logger.error(f"Failed to delete file '{file_id}': {e}")
            raise

    async def list_files(self, user_email: str) -> List[FileMetadata]:
        """列出用户的所有文件"""
        metadata_dir = self._get_metadata_dir(user_email)
        files = []

        for metadata_file in metadata_dir.glob("*.json"):
            try:
                metadata = await self._load_metadata(metadata_file)
                if metadata:
                    files.append(metadata)
            except Exception as e:
                logger.error(f"Failed to load metadata file '{metadata_file}': {e}")
                continue

        # 按上传时间倒序排列
        files.sort(key=lambda f: f.upload_time, reverse=True)
        return files

    async def get_file_metadata(self, file_id: str, user_email: str) -> Optional[FileMetadata]:
        """获取文件元数据"""
        metadata_path = self._get_metadata_path(user_email, file_id)
        if not metadata_path.exists():
            return None

        try:
            return await self._load_metadata(metadata_path)
        except Exception as e:
            logger.error(f"Failed to load metadata for file '{file_id}': {e}")
            raise

    async def _save_metadata(self, metadata: FileMetadata) -> None:
        """保存元数据到 JSON 文件"""
        import json

        metadata_path = self._get_metadata_path(metadata.user_email, metadata.file_id)
        with open(metadata_path, "w", encoding="utf-8") as f:
            json.dump(metadata.to_dict(), f, ensure_ascii=False, indent=2)

    async def _load_metadata(self, metadata_path: Path) -> Optional[FileMetadata]:
        """从 JSON 文件加载元数据"""
        import json

        with open(metadata_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        return FileMetadata(
            file_id=data["file_id"],
            filename=data["filename"],
            file_path=data["file_path"],
            file_size=data["file_size"],
            content_type=data["content_type"],
            user_email=data["user_email"],
            upload_time=datetime.fromisoformat(data["upload_time"]),
        )


# 全局实例
local_file_storage = LocalFileStorage()
