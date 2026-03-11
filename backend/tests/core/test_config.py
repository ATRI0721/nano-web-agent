"""
Comprehensive unit tests for app.core.config module.

Tests cover:
- Environment variable loading
- Configuration validation (required fields)
- Default values
- Various configuration sections (API, Redis, JWT, MCP, Vector DB)
- Edge cases and exception handling
"""

import os
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest
from pydantic import ValidationError

from app.core.config import Config, config


class TestConfigDefaults:
    """Test default configuration values."""

    def test_api_v1_str_default(self):
        """Test default API v1 string."""
        assert Config.API_V1_STR == "/api/v1"

    def test_frontend_url_default(self):
        """Test default frontend URL."""
        assert Config.FRONTEND_URL == "http://localhost:5173"

    def test_algorithm_default(self):
        """Test default JWT algorithm."""
        assert Config.ALGORITHM == "HS256"

    def test_token_expire_minutes_default(self):
        """Test default access token expiration."""
        assert Config.ACCESS_TOKEN_EXPIRE_MINUTES == 3 * 24 * 60  # 3 days

    def test_redis_url_default(self):
        """Test default Redis URL."""
        assert Config.REDIS_URL == "redis://localhost:6379"

    def test_system_user_email_default(self):
        """Test default system user email."""
        assert Config.SYSTEM_USER_EMAIL == "system@nanowebagent.internal"

    def test_system_user_id_default(self):
        """Test default system user ID."""
        assert Config.SYSTEM_USER_ID == "system-user-internal"

    def test_mcp_timeout_default(self):
        """Test default MCP timeout."""
        assert Config.MCP_TIMEOUT == 30

    def test_mcp_max_retries_default(self):
        """Test default MCP max retries."""
        assert Config.MCP_MAX_RETRIES == 3

    def test_mcp_retry_delay_default(self):
        """Test default MCP retry delay."""
        assert Config.MCP_RETRY_DELAY == 1

    def test_ollama_base_url_default(self):
        """Test default Ollama base URL."""
        assert Config.OLLAMA_BASE_URL == "http://localhost:11434"

    def test_ollama_embedding_model_default(self):
        """Test default Ollama embedding model."""
        assert Config.OLLAMA_EMBEDDING_MODEL == "quentinz/bge-large-zh-v1.5:latest"


class TestConfigPaths:
    """Test path-related configuration."""

    def test_base_dir_is_path(self):
        """Test that BASE_DIR is a Path object."""
        assert isinstance(Config.BASE_DIR, Path)

    def test_base_dir_exists(self):
        """Test that BASE_DIR points to an existing directory."""
        assert Config.BASE_DIR.exists()
        assert Config.BASE_DIR.is_dir()

    def test_data_dir_is_path(self):
        """Test that DATA_DIR is a Path object."""
        assert isinstance(Config.DATA_DIR, Path)

    def test_data_dir_is_under_base_dir(self):
        """Test that DATA_DIR is under BASE_DIR."""
        assert Config.DATA_DIR.parent == Config.BASE_DIR
        assert Config.DATA_DIR.name == "data"

    def test_mcp_config_file_is_path(self):
        """Test that MCP_CONFIG_FILE is a Path object."""
        assert isinstance(Config.MCP_CONFIG_FILE, Path)

    def test_mcp_config_file_path(self):
        """Test MCP config file path structure."""
        assert Config.MCP_CONFIG_FILE.parent.name == "mcp_servers.yaml"
        assert Config.MCP_CONFIG_FILE.parent.parent.name == "config"

    def test_vector_db_dir_is_path(self):
        """Test that VECTOR_DB_DIR is a Path object."""
        assert isinstance(Config.VECTOR_DB_DIR, Path)

    def test_vector_db_dir_is_under_data_dir(self):
        """Test that VECTOR_DB_DIR is under DATA_DIR."""
        assert Config.VECTOR_DB_DIR.parent == Config.DATA_DIR
        assert Config.VECTOR_DB_DIR.name == "vector_db"


class TestConfigRequiredFields:
    """Test required field validation."""

    def test_config_instance_exists(self):
        """Test that config instance is created (env vars are set)."""
        assert config is not None
        assert isinstance(config, Config)

    def test_secret_key_is_required(self):
        """Test that SECRET_KEY is required."""
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(ValidationError) as exc_info:
                Config()
        assert "SECRET_KEY" in str(exc_info.value)

    def test_openai_api_key_is_required(self):
        """Test that OPENAI_API_KEY is required."""
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(ValidationError) as exc_info:
                Config()
        assert "OPENAI_API_KEY" in str(exc_info.value)

    def test_openai_base_url_is_required(self):
        """Test that OPENAI_BASE_URL is required."""
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(ValidationError) as exc_info:
                Config()
        assert "OPENAI_BASE_URL" in str(exc_info.value)

    def test_openai_model_is_required(self):
        """Test that OPENAI_MODEL is required."""
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(ValidationError) as exc_info:
                Config()
        assert "OPENAI_MODEL" in str(exc_info.value)

    def test_all_required_fields_at_once(self):
        """Test that all required fields are validated together."""
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(ValidationError) as exc_info:
                Config()
        error_str = str(exc_info.value)
        assert "SECRET_KEY" in error_str
        assert "OPENAI_API_KEY" in error_str
        assert "OPENAI_BASE_URL" in error_str
        assert "OPENAI_MODEL" in error_str


class TestConfigEnvironmentLoading:
    """Test environment variable loading."""

    def test_load_secret_key_from_env(self):
        """Test loading SECRET_KEY from environment."""
        test_key = "test-secret-key-123"
        with patch.dict(os.environ, {"SECRET_KEY": test_key}, clear=True):
            # Set other required fields
            os.environ.update({
                "OPENAI_API_KEY": "test-api-key",
                "OPENAI_BASE_URL": "http://test.com",
                "OPENAI_MODEL": "test-model"
            })
            cfg = Config()
            assert cfg.SECRET_KEY == test_key

    def test_load_openai_api_key_from_env(self):
        """Test loading OPENAI_API_KEY from environment."""
        test_api_key = "sk-test-12345"
        env = {
            "SECRET_KEY": "test-key",
            "OPENAI_API_KEY": test_api_key,
            "OPENAI_BASE_URL": "http://test.com",
            "OPENAI_MODEL": "test-model"
        }
        with patch.dict(os.environ, env, clear=True):
            cfg = Config()
            assert cfg.OPENAI_API_KEY == test_api_key

    def test_load_openai_base_url_from_env(self):
        """Test loading OPENAI_BASE_URL from environment."""
        test_base_url = "https://api.openai.com/v1"
        env = {
            "SECRET_KEY": "test-key",
            "OPENAI_API_KEY": "test-key",
            "OPENAI_BASE_URL": test_base_url,
            "OPENAI_MODEL": "test-model"
        }
        with patch.dict(os.environ, env, clear=True):
            cfg = Config()
            assert cfg.OPENAI_BASE_URL == test_base_url

    def test_load_openai_model_from_env(self):
        """Test loading OPENAI_MODEL from environment."""
        test_model = "gpt-4-turbo"
        env = {
            "SECRET_KEY": "test-key",
            "OPENAI_API_KEY": "test-key",
            "OPENAI_BASE_URL": "http://test.com",
            "OPENAI_MODEL": test_model
        }
        with patch.dict(os.environ, env, clear=True):
            cfg = Config()
            assert cfg.OPENAI_MODEL == test_model

    def test_override_default_redis_url(self):
        """Test overriding default Redis URL."""
        custom_redis = "redis://custom-redis:6380"
        env = {
            "SECRET_KEY": "test-key",
            "OPENAI_API_KEY": "test-key",
            "OPENAI_BASE_URL": "http://test.com",
            "OPENAI_MODEL": "test-model",
            "REDIS_URL": custom_redis
        }
        with patch.dict(os.environ, env, clear=True):
            cfg = Config()
            assert cfg.REDIS_URL == custom_redis

    def test_override_default_api_v1_str(self):
        """Test overriding default API v1 string."""
        custom_api_str = "/api/v2"
        env = {
            "SECRET_KEY": "test-key",
            "OPENAI_API_KEY": "test-key",
            "OPENAI_BASE_URL": "http://test.com",
            "OPENAI_MODEL": "test-model",
            "API_V1_STR": custom_api_str
        }
        with patch.dict(os.environ, env, clear=True):
            cfg = Config()
            assert cfg.API_V1_STR == custom_api_str

    def test_override_mcp_timeout(self):
        """Test overriding default MCP timeout."""
        custom_timeout = 60
        env = {
            "SECRET_KEY": "test-key",
            "OPENAI_API_KEY": "test-key",
            "OPENAI_BASE_URL": "http://test.com",
            "OPENAI_MODEL": "test-model",
            "MCP_TIMEOUT": str(custom_timeout)
        }
        with patch.dict(os.environ, env, clear=True):
            cfg = Config()
            assert cfg.MCP_TIMEOUT == custom_timeout


class TestConfigTypes:
    """Test configuration field types."""

    def test_secret_key_is_string(self):
        """Test SECRET_KEY is string type."""
        assert isinstance(config.SECRET_KEY, str)

    def test_openai_api_key_is_string(self):
        """Test OPENAI_API_KEY is string type."""
        assert isinstance(config.OPENAI_API_KEY, str)

    def test_openai_base_url_is_string(self):
        """Test OPENAI_BASE_URL is string type."""
        assert isinstance(config.OPENAI_BASE_URL, str)

    def test_openai_model_is_string(self):
        """Test OPENAI_MODEL is string type."""
        assert isinstance(config.OPENAI_MODEL, str)

    def test_redis_url_is_string(self):
        """Test REDIS_URL is string type."""
        assert isinstance(config.REDIS_URL, str)

    def test_algorithm_is_string(self):
        """Test ALGORITHM is string type."""
        assert isinstance(config.ALGORITHM, str)

    def test_access_token_expire_minutes_is_int(self):
        """Test ACCESS_TOKEN_EXPIRE_MINUTES is integer type."""
        assert isinstance(config.ACCESS_TOKEN_EXPIRE_MINUTES, int)

    def test_mcp_timeout_is_int(self):
        """Test MCP_TIMEOUT is integer type."""
        assert isinstance(config.MCP_TIMEOUT, int)

    def test_mcp_max_retries_is_int(self):
        """Test MCP_MAX_RETRIES is integer type."""
        assert isinstance(config.MCP_MAX_RETRIES, int)

    def test_mcp_retry_delay_is_int(self):
        """Test MCP_RETRY_DELAY is integer type."""
        assert isinstance(config.MCP_RETRY_DELAY, int)


class TestConfigMCPSettings:
    """Test MCP-specific configuration settings."""

    def test_mcp_config_file_resolves_correctly(self):
        """Test MCP config file path resolution."""
        expected_path = Config.BASE_DIR / "config" / "mcp_servers.yaml"
        assert Config.MCP_CONFIG_FILE == expected_path

    def test_mcp_timeout_positive(self):
        """Test MCP timeout is positive."""
        assert Config.MCP_TIMEOUT > 0

    def test_mcp_max_retries_positive(self):
        """Test MCP max retries is positive."""
        assert Config.MCP_MAX_RETRIES > 0

    def test_mcp_retry_delay_positive(self):
        """Test MCP retry delay is positive."""
        assert Config.MCP_RETRY_DELAY > 0

    def test_mcp_all_configurations(self):
        """Test all MCP configuration values."""
        assert hasattr(Config, "MCP_CONFIG_FILE")
        assert hasattr(Config, "MCP_TIMEOUT")
        assert hasattr(Config, "MCP_MAX_RETRIES")
        assert hasattr(Config, "MCP_RETRY_DELAY")


class TestConfigVectorDBSettings:
    """Test Vector DB-specific configuration settings."""

    def test_vector_db_dir_resolves_correctly(self):
        """Test vector DB directory path resolution."""
        expected_path = Config.DATA_DIR / "vector_db"
        assert Config.VECTOR_DB_DIR == expected_path

    def test_ollama_base_url_is_string(self):
        """Test Ollama base URL is string."""
        assert isinstance(Config.OLLAMA_BASE_URL, str)

    def test_ollama_embedding_model_is_string(self):
        """Test Ollama embedding model is string."""
        assert isinstance(Config.OLLAMA_EMBEDDING_MODEL, str)

    def test_ollama_base_url_format(self):
        """Test Ollama base URL format."""
        assert Config.OLLAMA_BASE_URL.startswith("http://")
        assert "localhost" in Config.OLLAMA_BASE_URL
        assert "11434" in Config.OLLAMA_BASE_URL

    def test_vector_db_all_configurations(self):
        """Test all vector DB configuration values."""
        assert hasattr(Config, "VECTOR_DB_DIR")
        assert hasattr(Config, "OLLAMA_BASE_URL")
        assert hasattr(Config, "OLLAMA_EMBEDDING_MODEL")


class TestConfigJWTSettings:
    """Test JWT-specific configuration settings."""

    def test_algorithm_is_hs256(self):
        """Test JWT algorithm is HS256."""
        assert Config.ALGORITHM == "HS256"

    def test_access_token_expire_minutes_is_three_days(self):
        """Test access token expiration is 3 days."""
        expected_minutes = 3 * 24 * 60
        assert Config.ACCESS_TOKEN_EXPIRE_MINUTES == expected_minutes

    def test_secret_key_is_not_empty(self):
        """Test SECRET_KEY is not empty."""
        assert len(config.SECRET_KEY) > 0


class TestConfigSystemUserSettings:
    """Test system user configuration settings."""

    def test_system_user_email_format(self):
        """Test system user email has correct format."""
        assert "@" in Config.SYSTEM_USER_EMAIL
        assert ".internal" in Config.SYSTEM_USER_EMAIL

    def test_system_user_id_is_not_empty(self):
        """Test system user ID is not empty."""
        assert len(Config.SYSTEM_USER_ID) > 0

    def test_system_user_email_is_internal(self):
        """Test system user email is internal domain."""
        assert Config.SYSTEM_USER_EMAIL.endswith(".internal")


class TestConfigEdgeCases:
    """Test edge cases and boundary conditions."""

    def test_empty_secret_key_raises_error(self):
        """Test that empty SECRET_KEY raises validation error."""
        env = {
            "SECRET_KEY": "",
            "OPENAI_API_KEY": "test-key",
            "OPENAI_BASE_URL": "http://test.com",
            "OPENAI_MODEL": "test-model"
        }
        with patch.dict(os.environ, env, clear=True):
            with pytest.raises(ValidationError):
                Config()

    def test_empty_openai_api_key_raises_error(self):
        """Test that empty OPENAI_API_KEY raises validation error."""
        env = {
            "SECRET_KEY": "test-key",
            "OPENAI_API_KEY": "",
            "OPENAI_BASE_URL": "http://test.com",
            "OPENAI_MODEL": "test-model"
        }
        with patch.dict(os.environ, env, clear=True):
            with pytest.raises(ValidationError):
                Config()

    def test_negative_mcp_timeout_is_accepted(self):
        """Test that negative MCP timeout is accepted (type coercion)."""
        env = {
            "SECRET_KEY": "test-key",
            "OPENAI_API_KEY": "test-key",
            "OPENAI_BASE_URL": "http://test.com",
            "OPENAI_MODEL": "test-model",
            "MCP_TIMEOUT": "-1"
        }
        with patch.dict(os.environ, env, clear=True):
            cfg = Config()
            # Pydantic will coerce this to int
            assert isinstance(cfg.MCP_TIMEOUT, int)

    def test_zero_mcp_max_retries(self):
        """Test MCP max retries can be zero."""
        env = {
            "SECRET_KEY": "test-key",
            "OPENAI_API_KEY": "test-key",
            "OPENAI_BASE_URL": "http://test.com",
            "OPENAI_MODEL": "test-model",
            "MCP_MAX_RETRIES": "0"
        }
        with patch.dict(os.environ, env, clear=True):
            cfg = Config()
            assert cfg.MCP_MAX_RETRIES == 0

    def test_large_token_expire_minutes(self):
        """Test large token expiration value."""
        large_minutes = 365 * 24 * 60  # 1 year
        env = {
            "SECRET_KEY": "test-key",
            "OPENAI_API_KEY": "test-key",
            "OPENAI_BASE_URL": "http://test.com",
            "OPENAI_MODEL": "test-model",
            "ACCESS_TOKEN_EXPIRE_MINUTES": str(large_minutes)
        }
        with patch.dict(os.environ, env, clear=True):
            cfg = Config()
            assert cfg.ACCESS_TOKEN_EXPIRE_MINUTES == large_minutes


class TestConfigSingleton:
    """Test config singleton instance."""

    def test_config_is_singleton(self):
        """Test that config is a singleton instance."""
        from app.core.config import config as config1
        from app.core.config import config as config2
        assert config1 is config2

    def test_config_instance_attributes(self):
        """Test config instance has all required attributes."""
        required_attrs = [
            "API_V1_STR",
            "FRONTEND_URL",
            "BASE_DIR",
            "DATA_DIR",
            "REDIS_URL",
            "ALGORITHM",
            "ACCESS_TOKEN_EXPIRE_MINUTES",
            "SECRET_KEY",
            "OPENAI_API_KEY",
            "OPENAI_BASE_URL",
            "OPENAI_MODEL",
            "SYSTEM_USER_EMAIL",
            "SYSTEM_USER_ID",
            "MCP_CONFIG_FILE",
            "MCP_TIMEOUT",
            "MCP_MAX_RETRIES",
            "MCP_RETRY_DELAY",
            "VECTOR_DB_DIR",
            "OLLAMA_BASE_URL",
            "OLLAMA_EMBEDDING_MODEL",
        ]
        for attr in required_attrs:
            assert hasattr(config, attr), f"Config missing attribute: {attr}"


class TestConfigModelConfig:
    """Test Pydantic model configuration."""

    def test_model_config_extra_ignore(self):
        """Test that extra fields are ignored."""
        env = {
            "SECRET_KEY": "test-key",
            "OPENAI_API_KEY": "test-key",
            "OPENAI_BASE_URL": "http://test.com",
            "OPENAI_MODEL": "test-model",
            "RANDOM_EXTRA_FIELD": "should_be_ignored"
        }
        with patch.dict(os.environ, env, clear=True):
            cfg = Config()
            # Extra field should be ignored, not raise error
            assert not hasattr(cfg, "RANDOM_EXTRA_FIELD")

    def test_model_config_env_file(self):
        """Test that .env file is configured."""
        assert hasattr(Config.model_config, "env_file")
        assert Config.model_config["env_file"] == ".env"

    def test_model_config_env_file_encoding(self):
        """Test that .env file encoding is UTF-8."""
        assert hasattr(Config.model_config, "env_file_encoding")
        assert Config.model_config["env_file_encoding"] == "utf-8"


class TestConfigIntegration:
    """Integration tests for configuration."""

    def test_full_config_with_all_env_vars(self):
        """Test creating config with all environment variables set."""
        env = {
            "SECRET_KEY": "my-super-secret-key",
            "OPENAI_API_KEY": "sk-test-key-12345",
            "OPENAI_BASE_URL": "https://api.openai.com/v1",
            "OPENAI_MODEL": "gpt-4",
            "API_V1_STR": "/api/v2",
            "FRONTEND_URL": "https://example.com",
            "REDIS_URL": "redis://redis.example.com:6379",
            "ACCESS_TOKEN_EXPIRE_MINUTES": "1440",
            "SYSTEM_USER_EMAIL": "admin@example.com",
            "SYSTEM_USER_ID": "admin-123",
            "MCP_TIMEOUT": "60",
            "MCP_MAX_RETRIES": "5",
            "MCP_RETRY_DELAY": "2",
            "OLLAMA_BASE_URL": "http://ollama.example.com:11434",
            "OLLAMA_EMBEDDING_MODEL": "nomic-embed-text",
        }
        with patch.dict(os.environ, env, clear=True):
            cfg = Config()
            assert cfg.SECRET_KEY == "my-super-secret-key"
            assert cfg.OPENAI_API_KEY == "sk-test-key-12345"
            assert cfg.OPENAI_BASE_URL == "https://api.openai.com/v1"
            assert cfg.OPENAI_MODEL == "gpt-4"
            assert cfg.API_V1_STR == "/api/v2"
            assert cfg.FRONTEND_URL == "https://example.com"
            assert cfg.REDIS_URL == "redis://redis.example.com:6379"
            assert cfg.ACCESS_TOKEN_EXPIRE_MINUTES == 1440
            assert cfg.SYSTEM_USER_EMAIL == "admin@example.com"
            assert cfg.SYSTEM_USER_ID == "admin-123"
            assert cfg.MCP_TIMEOUT == 60
            assert cfg.MCP_MAX_RETRIES == 5
            assert cfg.MCP_RETRY_DELAY == 2
            assert cfg.OLLAMA_BASE_URL == "http://ollama.example.com:11434"
            assert cfg.OLLAMA_EMBEDDING_MODEL == "nomic-embed-text"


# Pytest fixtures
@pytest.fixture
def clean_env():
    """Fixture to provide clean environment for tests."""
    original_env = os.environ.copy()
    os.environ.clear()
    yield
    os.environ.clear()
    os.environ.update(original_env)


@pytest.fixture
def minimal_env():
    """Fixture to provide minimal environment with required fields."""
    env = {
        "SECRET_KEY": "test-secret-key",
        "OPENAI_API_KEY": "test-openai-key",
        "OPENAI_BASE_URL": "http://localhost:8000",
        "OPENAI_MODEL": "gpt-3.5-turbo",
    }
    original_env = os.environ.copy()
    os.environ.clear()
    os.environ.update(env)
    yield
    os.environ.clear()
    os.environ.update(original_env)


@pytest.fixture
def full_env():
    """Fixture to provide full environment with all fields."""
    env = {
        "SECRET_KEY": "test-secret-key",
        "OPENAI_API_KEY": "test-openai-key",
        "OPENAI_BASE_URL": "http://localhost:8000",
        "OPENAI_MODEL": "gpt-3.5-turbo",
        "API_V1_STR": "/api/v1",
        "FRONTEND_URL": "http://localhost:3000",
        "REDIS_URL": "redis://localhost:6379",
        "ACCESS_TOKEN_EXPIRE_MINUTES": "4320",
        "SYSTEM_USER_EMAIL": "system@test.com",
        "SYSTEM_USER_ID": "system-test",
        "MCP_TIMEOUT": "30",
        "MCP_MAX_RETRIES": "3",
        "MCP_RETRY_DELAY": "1",
        "OLLAMA_BASE_URL": "http://localhost:11434",
        "OLLAMA_EMBEDDING_MODEL": "test-model",
    }
    original_env = os.environ.copy()
    os.environ.clear()
    os.environ.update(env)
    yield
    os.environ.clear()
    os.environ.update(original_env)
