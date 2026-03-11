"""
File Storage Infrastructure

文件存储基础设施层实现
"""

from .local_file_storage import LocalFileStorage, local_file_storage

__all__ = [
    "LocalFileStorage",
    "local_file_storage",
]
