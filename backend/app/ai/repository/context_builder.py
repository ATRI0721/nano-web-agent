"""基于 YAML 文件存储的 Context Builder 仓库实现"""

import os
import yaml
from pathlib import Path

from app.ai.repository.schema import ContextBuilderRepository
from app.core.config import config
from app.core.logger import logger


class FileSystemContextBuilderRepository(ContextBuilderRepository):
    """基于文件系统的 context builder 配置存储"""

    def __init__(self):
        """初始化 FileSystemContextBuilderRepository"""
        self._base_dir = config.DATA_DIR / "context_builders"
        # 验证数据目录
        if not self._base_dir.exists():
            self._base_dir.mkdir(parents=True, exist_ok=True)
            # 设置安全权限
            os.chmod(self._base_dir, 0o700)

    def _get_user_dir(self, user_email: str) -> Path:
        """获取用户 context builder 存储目录

        Args:
            user_email: 用户邮箱

        Returns:
            用户存储目录路径
        """
        user_dir = self._base_dir / user_email
        user_dir.mkdir(parents=True, exist_ok=True)
        return user_dir

    def _get_context_builder_path(self, user_email: str, name: str) -> Path:
        """获取 context builder 配置文件路径

        Args:
            user_email: 用户邮箱
            name: context builder 名称

        Returns:
            context builder 配置文件路径
        """
        return self._get_user_dir(user_email) / f"{name}.yaml"

    async def save_context_builder(self, user_email: str, name: str, config: dict) -> None:
        """保存 context builder 配置到 YAML 文件

        Args:
            user_email: 用户邮箱
            name: context builder 名称
            config: context builder 配置字典

        Raises:
            FileExistsError: context builder 已存在时
            ValueError: 参数无效时
        """
        # 添加参数验证
        if not user_email or not isinstance(user_email, str):
            raise ValueError("User email must be a non-empty string")
        if not name or not isinstance(name, str):
            raise ValueError("Name must be a non-empty string")
        if not config or not isinstance(config, dict):
            raise ValueError("Config must be a dictionary")

        builder_path = self._get_context_builder_path(user_email, name)

        if builder_path.exists():
            raise FileExistsError(f"Context builder '{name}' already exists for user '{user_email}'")

        try:
            with open(builder_path, "w", encoding="utf-8") as f:
                yaml.dump(config, f, allow_unicode=True, default_flow_style=False)
            logger.info(f"Saved context builder '{name}' for user '{user_email}'")
        except Exception as e:
            logger.error(f"Failed to save context builder '{name}': {e}")
            raise

    async def get_context_builder(self, user_email: str, name: str) -> dict | None:
        """获取 context builder 配置

        Args:
            user_email: 用户邮箱
            name: context builder 名称

        Returns:
            context builder 配置字典，如果不存在则返回 None

        Raises:
            ValueError: 参数无效时
        """
        # 添加参数验证
        if not user_email or not isinstance(user_email, str):
            raise ValueError("User email must be a non-empty string")
        if not name or not isinstance(name, str):
            raise ValueError("Name must be a non-empty string")

        builder_path = self._get_context_builder_path(user_email, name)

        if not builder_path.exists():
            return None

        try:
            with open(builder_path, "r", encoding="utf-8") as f:
                return yaml.safe_load(f)
        except Exception as e:
            logger.error(f"Failed to load context builder '{name}': {e}")
            raise

    async def list_context_builders(self, user_email: str) -> list[dict]:
        """列出用户的所有 context builder

        Args:
            user_email: 用户邮箱

        Returns:
            context builder 配置字典列表

        Raises:
            ValueError: 参数无效时
        """
        # 添加参数验证
        if not user_email or not isinstance(user_email, str):
            raise ValueError("User email must be a non-empty string")

        user_dir = self._get_user_dir(user_email)
        builders = []

        for builder_file in user_dir.glob("*.yaml"):
            try:
                with open(builder_file, "r", encoding="utf-8") as f:
                    config = yaml.safe_load(f)
                    if config:
                        builders.append(config)
            except Exception as e:
                logger.error(f"Failed to load context builder file '{builder_file}': {e}")
                continue

        return builders

    async def delete_context_builder(self, user_email: str, name: str) -> bool:
        """删除 context builder 配置

        Args:
            user_email: 用户邮箱
            name: context builder 名称

        Returns:
            是否删除成功

        Raises:
            ValueError: 参数无效时
        """
        # 添加参数验证
        if not user_email or not isinstance(user_email, str):
            raise ValueError("User email must be a non-empty string")
        if not name or not isinstance(name, str):
            raise ValueError("Name must be a non-empty string")

        builder_path = self._get_context_builder_path(user_email, name)

        if not builder_path.exists():
            return False

        try:
            builder_path.unlink()
            logger.info(f"Deleted context builder '{name}' for user '{user_email}'")
            return True
        except Exception as e:
            logger.error(f"Failed to delete context builder '{name}': {e}")
            raise

    async def update_context_builder(self, user_email: str, name: str, config: dict) -> bool:
        """更新 context builder 配置

        Args:
            user_email: 用户邮箱
            name: context builder 名称
            config: 新的 context builder 配置字典

        Returns:
            是否更新成功

        Raises:
            ValueError: 参数无效时
        """
        # 添加参数验证
        if not user_email or not isinstance(user_email, str):
            raise ValueError("User email must be a non-empty string")
        if not name or not isinstance(name, str):
            raise ValueError("Name must be a non-empty string")
        if not config or not isinstance(config, dict):
            raise ValueError("Config must be a dictionary")

        builder_path = self._get_context_builder_path(user_email, name)

        if not builder_path.exists():
            return False

        try:
            with open(builder_path, "w", encoding="utf-8") as f:
                yaml.dump(config, f, allow_unicode=True, default_flow_style=False)
            logger.info(f"Updated context builder '{name}' for user '{user_email}'")
            return True
        except Exception as e:
            logger.error(f"Failed to update context builder '{name}': {e}")
            raise


# 全局实例
context_builder_repository = FileSystemContextBuilderRepository()
