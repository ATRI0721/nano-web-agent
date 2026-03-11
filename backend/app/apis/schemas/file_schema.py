"""
File API Schemas

文件相关的 API 数据模型
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


# ============================================================================
# File Models
# ============================================================================

class FileMetadataBase(BaseModel):
    """Base file metadata model"""
    file_id: str = Field(..., description="文件 ID")
    filename: str = Field(..., description="原始文件名")
    file_size: int = Field(..., description="文件大小（字节）")
    content_type: str = Field(..., description="文件 MIME 类型")
    upload_time: datetime = Field(..., description="上传时间")


class FileUploadResponse(BaseModel):
    """File upload response model"""
    file_id: str = Field(..., description="文件 ID")
    filename: str = Field(..., description="原始文件名")
    file_size: int = Field(..., description="文件大小（字节）")
    content_type: str = Field(..., description="文件 MIME 类型")
    upload_time: datetime = Field(..., description="上传时间")


class FileListResponse(BaseModel):
    """File list response model"""
    files: list[FileUploadResponse] = Field(default_factory=list, description="文件列表")
    total: int = Field(..., description="文件总数")


class FileDeleteResponse(BaseModel):
    """File delete response model"""
    detail: str = Field(..., description="操作结果消息")


class FileUploadConfig(BaseModel):
    """File upload configuration model"""
    allowed_content_types: list[str] = Field(..., description="允许的文件类型")
    max_file_size: int = Field(..., description="最大文件大小（字节）")
    max_file_size_mb: float = Field(..., description="最大文件大小（MB）")


# ============================================================================
# Error Models
# ============================================================================

class FileErrorResponse(BaseModel):
    """File error response model"""
    detail: str = Field(..., description="错误消息")
    error_code: Optional[str] = Field(None, description="错误代码")
