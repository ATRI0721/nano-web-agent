"""
Application configuration using Pydantic Settings.

Configuration is loaded from environment variables and .env file.
Required fields include SECRET_KEY, OPENAI_API_KEY, OPENAI_BASE_URL,
and OPENAI_MODEL.
"""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Config(BaseSettings):
    API_V1_STR: str = "/api/v1"
    FRONTEND_URL: str = "http://localhost:5173"

    BASE_DIR: Path = Path(__file__).parent.parent.resolve()

    DATA_DIR: Path = BASE_DIR.parent / "data"

    # Redis Configuration
    REDIS_URL: str = "redis://localhost:6379"

    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 3 * 24 * 60  # 3 days

    # ------------------ 必填项（必须传入环境变量） ------------------
    SECRET_KEY: str = Field(..., description="JWT secret key")

    OPENAI_API_KEY: str = Field(..., description="OpenAI API key")
    OPENAI_BASE_URL: str = Field(..., description="OpenAI API base url")
    OPENAI_MODEL: str = Field(..., description="OpenAI model name")

    # ------------------ 配置 ------------------
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # ------------------ 系统账号配置 ------------------
    SYSTEM_USER_EMAIL: str = "system@nanowebagent.internal"
    SYSTEM_USER_ID: str = "system-user-internal"

    # ------------------ MCP 配置 ------------------
    # MCP 服务器配置文件路径
    MCP_CONFIG_FILE: Path = BASE_DIR / "ai" / "tools" / "mcp" / "mcp_servers.yaml"
    # MCP 连接超时（秒）
    MCP_TIMEOUT: int = 30
    # MCP 最大重试次数
    MCP_MAX_RETRIES: int = 3
    # MCP 重试延迟（秒）
    MCP_RETRY_DELAY: int = 1

    # ------------------ 向量数据库配置 ------------------
    # 向量数据库持久化目录
    VECTOR_DB_DIR: Path = DATA_DIR / "vector_db"
    # Ollama API 地址
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    # Ollama 嵌入模型
    OLLAMA_EMBEDDING_MODEL: str = "quentinz/bge-large-zh-v1.5:latest"

    # ------------------ 工具结果截断配置 ------------------
    # 工具结果最大字符数（约等于 token 数的 3-4 倍）
    TOOL_RESULT_MAX_CHARS: int = 50000
    # 截断时保留的尾部字符数
    TOOL_RESULT_TAIL_CHARS: int = 5000


config = Config()

