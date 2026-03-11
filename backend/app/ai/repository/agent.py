"""基于 YAML 文件存储的 Agent 仓库实现"""

import os
import yaml
from pathlib import Path
from typing import Any

from app.ai.repository.schema import AgentRepository
from app.core.config import config
from app.core.logger import logger


class FileSystemAgentRepository(AgentRepository):
    """基于文件系统的 agent 配置存储"""

    def __init__(self):
        """初始化 FileSystemAgentRepository"""
        self._base_dir = config.DATA_DIR / "agents"
        # 验证数据目录
        if not self._base_dir.exists():
            self._base_dir.mkdir(parents=True, exist_ok=True)
            # 设置安全权限
            os.chmod(self._base_dir, 0o700)

    def _get_user_dir(self, user_email: str) -> Path:
        """获取用户 agent 存储目录

        Args:
            user_email: 用户邮箱

        Returns:
            用户存储目录路径
        """
        user_dir = self._base_dir / user_email
        user_dir.mkdir(parents=True, exist_ok=True)
        return user_dir

    def _get_agent_path(self, user_email: str, name: str) -> Path:
        """获取 agent 配置文件路径

        Args:
            user_email: 用户邮箱
            name: agent 名称

        Returns:
            agent 配置文件路径
        """
        return self._get_user_dir(user_email) / f"{name}.yaml"

    async def save_agent(self, user_email: str, name: str, config: dict) -> None:
        """保存 agent 配置到 YAML 文件

        Args:
            user_email: 用户邮箱
            name: agent 名称
            config: agent 配置字典

        Raises:
            FileExistsError: agent 已存在时
            ValueError: 参数无效时

        Returns:
            None
        """
        # 添加参数验证
        if not user_email or not isinstance(user_email, str):
            raise ValueError("User email must be a non-empty string")
        if not name or not isinstance(name, str):
            raise ValueError("Name must be a non-empty string")
        if not config or not isinstance(config, dict):
            raise ValueError("Config must be a dictionary")

        agent_path = self._get_agent_path(user_email, name)

        if agent_path.exists():
            raise FileExistsError(f"Agent '{name}' already exists for user '{user_email}'")

        try:
            with open(agent_path, "w", encoding="utf-8") as f:
                yaml.dump(config, f, allow_unicode=True, default_flow_style=False)
            logger.info(f"Saved agent '{name}' for user '{user_email}'")
        except Exception as e:
            logger.error(f"Failed to save agent '{name}': {e}")
            raise

    async def get_agent(self, user_email: str, name: str) -> dict | None:
        """获取 agent 配置

        Args:
            user_email: 用户邮箱
            name: agent 名称

        Returns:
            agent 配置字典，如果不存在则返回 None

        Raises:
            ValueError: 参数无效时
        """
        # 添加参数验证
        if not user_email or not isinstance(user_email, str):
            raise ValueError("User email must be a non-empty string")
        if not name or not isinstance(name, str):
            raise ValueError("Name must be a non-empty string")

        agent_path = self._get_agent_path(user_email, name)

        if not agent_path.exists():
            return None

        try:
            with open(agent_path, "r", encoding="utf-8") as f:
                return yaml.safe_load(f)
        except Exception as e:
            logger.error(f"Failed to load agent '{name}': {e}")
            raise

    async def list_agents(self, user_email: str) -> list[dict]:
        """列出用户的所有 agent

        Args:
            user_email: 用户邮箱

        Returns:
            agent 配置字典列表

        Raises:
            ValueError: 参数无效时
        """
        # 添加参数验证
        if not user_email or not isinstance(user_email, str):
            raise ValueError("User email must be a non-empty string")

        user_dir = self._get_user_dir(user_email)
        agents = []

        for agent_file in user_dir.glob("*.yaml"):
            try:
                with open(agent_file, "r", encoding="utf-8") as f:
                    config = yaml.safe_load(f)
                    if config:
                        agents.append(config)
            except Exception as e:
                logger.error(f"Failed to load agent file '{agent_file}': {e}")
                continue

        return agents

    async def delete_agent(self, user_email: str, name: str) -> bool:
        """删除 agent 配置

        Args:
            user_email: 用户邮箱
            name: agent 名称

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

        agent_path = self._get_agent_path(user_email, name)

        if not agent_path.exists():
            return False

        try:
            agent_path.unlink()
            logger.info(f"Deleted agent '{name}' for user '{user_email}'")
            return True
        except Exception as e:
            logger.error(f"Failed to delete agent '{name}': {e}")
            raise

    async def update_agent(self, user_email: str, name: str, config: dict) -> bool:
        """更新 agent 配置

        Args:
            user_email: 用户邮箱
            name: agent 名称
            config: 新的 agent 配置字典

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

        agent_path = self._get_agent_path(user_email, name)

        if not agent_path.exists():
            return False

        try:
            with open(agent_path, "w", encoding="utf-8") as f:
                yaml.dump(config, f, allow_unicode=True, default_flow_style=False)
            logger.info(f"Updated agent '{name}' for user '{user_email}'")
            return True
        except Exception as e:
            logger.error(f"Failed to update agent '{name}': {e}")
            raise


# 全局实例
agent_repository = FileSystemAgentRepository()
