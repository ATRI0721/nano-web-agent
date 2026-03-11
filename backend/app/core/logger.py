"""Loguru logger configuration."""

import sys
from loguru import logger

from app.core.config import config


# 移除默认的 handler
logger.remove()


# ============================================================================
# 控制台输出配置
# ============================================================================

logger.add(
    sys.stdout,
    level="INFO",
    format=(
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
        "<level>{message}</level>"
    ),
    colorize=True,
    backtrace=True,
    diagnose=True,
)


# ============================================================================
# 文件输出配置
# ============================================================================

# 创建日志目录
log_dir = config.BASE_DIR.parent / "logs"
log_dir.mkdir(exist_ok=True)


# 通用日志文件（所有级别）
logger.add(
    log_dir / "app_{time:YYYY-MM-DD}.log",
    level="DEBUG",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} | {message}",
    rotation="00:00",  # 每天午夜轮转
    retention="30 days",  # 保留 30 天
    compression="zip",  # 压缩旧日志
    encoding="utf-8",
    backtrace=True,
    diagnose=True,
)


# 错误日志文件（仅 ERROR 及以上）
logger.add(
    log_dir / "error_{time:YYYY-MM-DD}.log",
    level="ERROR",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} | {message}",
    rotation="00:00",
    retention="90 days",  # 错误日志保留更久
    compression="zip",
    encoding="utf-8",
    backtrace=True,
    diagnose=True,
)


# ============================================================================
# 导出 logger
# ============================================================================

__all__ = ["logger"]
