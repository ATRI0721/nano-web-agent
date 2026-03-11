"""Memory repository implementation for markdown file storage."""

import os
from pathlib import Path
from typing import Literal

from app.ai.repository.schema import MemoryRepository
from app.core.config import config
from app.core.logger import logger


# 文件大小限制（10MB）
MAX_FILE_SIZE = 10 * 1024 * 1024


class FileSystemMemoryRepository(MemoryRepository):
    """基于文件系统的记忆存储"""

    def __init__(self):
        """初始化 FileSystemMemoryRepository"""
        self._base_dir = config.DATA_DIR / "memories"
        # 验证数据目录
        if not self._base_dir.exists():
            self._base_dir.mkdir(parents=True, exist_ok=True)
            # 设置安全权限
            os.chmod(self._base_dir, 0o700)

    def _get_user_dir(self, user_email: str) -> Path:
        """获取用户记忆存储目录

        Args:
            user_email: 用户邮箱

        Returns:
            用户存储目录路径
        """
        user_dir = self._base_dir / user_email
        user_dir.mkdir(parents=True, exist_ok=True)
        return user_dir

    def _get_memory_path(self, user_email: str, type: Literal["long_term", "short_term"]) -> Path:
        """获取记忆文件路径

        Args:
            user_email: 用户邮箱
            type: 记忆类型（long_term 或 short_term）

        Returns:
            记忆文件路径

        Raises:
            ValueError: type 参数值无效时
        """
        # 验证 type 参数
        if type not in ["long_term", "short_term"]:
            raise ValueError(f"Invalid memory type: {type}. Must be 'long_term' or 'short_term'")

        filename = f"{type}_memory.md"
        return self._get_user_dir(user_email) / filename

    async def get_memory(self, user_email: str, type: Literal["long_term", "short_term"]) -> str:
        """获取用户指定类型的记忆

        Args:
            user_email: 用户邮箱
            type: 记忆类型（long_term 或 short_term）

        Returns:
            记忆内容字符串

        Raises:
            ValueError: 文件大小超过限制时
        """
        memory_path = self._get_memory_path(user_email, type)

        if not memory_path.exists():
            return ""

        try:
            # 检查文件大小
            file_size = memory_path.stat().st_size
            if file_size > MAX_FILE_SIZE:
                raise ValueError(f"Memory file size ({file_size} bytes) exceeds limit ({MAX_FILE_SIZE} bytes)")

            with open(memory_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            logger.error(f"Failed to load {type} memory for user '{user_email}': {e}")
            raise

    async def append_memory(self, user_email: str, content: str, type: Literal["long_term", "short_term"]) -> None:
        """追加记忆内容

        Args:
            user_email: 用户邮箱
            content: 要追加的内容
            type: 记忆类型（long_term 或 short_term）

        Raises:
            ValueError: 文件大小超过限制时
        """
        memory_path = self._get_memory_path(user_email, type)

        try:
            # 读取现有内容
            existing_content = ""
            if memory_path.exists():
                with open(memory_path, "r", encoding="utf-8") as f:
                    existing_content = f.read()

            # 追加新内容
            updated_content = existing_content + "\n" + content if existing_content else content

            # 检查新内容大小
            if len(updated_content.encode('utf-8')) > MAX_FILE_SIZE:
                raise ValueError(f"Memory file size would exceed limit ({MAX_FILE_SIZE} bytes)")

            # 写入文件
            with open(memory_path, "w", encoding="utf-8") as f:
                f.write(updated_content)

            logger.info(f"Appended to {type} memory for user '{user_email}'")
        except Exception as e:
            logger.error(f"Failed to append to {type} memory for user '{user_email}': {e}")
            raise

    async def update_memory(self, user_email: str, content: str, type: Literal["long_term", "short_term"]) -> None:
        """更新记忆内容

        Args:
            user_email: 用户邮箱
            content: 新的记忆内容
            type: 记忆类型（long_term 或 short_term）

        Raises:
            ValueError: 内容大小超过限制时
        """
        memory_path = self._get_memory_path(user_email, type)

        try:
            # 检查内容大小
            content_size = len(content.encode('utf-8'))
            if content_size > MAX_FILE_SIZE:
                raise ValueError(f"Memory content size ({content_size} bytes) exceeds limit ({MAX_FILE_SIZE} bytes)")

            with open(memory_path, "w", encoding="utf-8") as f:
                f.write(content)
            logger.info(f"Updated {type} memory for user '{user_email}'")
        except Exception as e:
            logger.error(f"Failed to update {type} memory for user '{user_email}': {e}")
            raise


# 全局实例
memory_repository = FileSystemMemoryRepository()
