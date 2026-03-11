"""
File API Routes

文件上传、下载、删除等 API 接口
"""

import re
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException, status
from fastapi.responses import StreamingResponse

from app.apis.schemas.file_schema import (
    FileDeleteResponse,
    FileListResponse,
    FileUploadResponse,
    FileUploadConfig,
)
from app.application.services.file import FileService
from app.core.deps import CurrentUser
from app.infrastructure.file_storage.local_file_storage import local_file_storage
from app.core.logger import logger


router = APIRouter(tags=["files"], prefix="/files")

# 创建文件服务实例
file_service = FileService(storage=local_file_storage)


@router.get("/config", response_model=FileUploadConfig)
async def get_upload_config(current_user: CurrentUser):
    """获取文件上传配置（允许的文件类型和大小限制）"""
    allowed_types = list(file_service.get_allowed_content_types())
    max_size = file_service.get_max_file_size()
    return FileUploadConfig(
        allowed_content_types=allowed_types,
        max_file_size=max_size,
        max_file_size_mb=round(max_size / (1024 * 1024), 2),
    )


@router.post("/upload", response_model=FileUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_file(current_user: CurrentUser, file: UploadFile = File(...)):
    """
    上传文件

    支持的文件类型:
    - 图片: JPEG, PNG, GIF, WebP
    - 文档: PDF, TXT, Markdown, JSON, CSV

    最大文件大小: 50MB
    """
    # ==================== 文件名安全验证 ====================
    # 验证文件名不为空
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename is required"
        )

    # 检查路径遍历攻击（防止 ../ 等路径遍历字符）
    if ".." in file.filename or file.filename.startswith("/"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid filename: path traversal detected"
        )

    # 检查文件名长度（大多数文件系统限制为255字符）
    if len(file.filename) > 255:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename too long (max 255 characters)"
        )

    # 检查文件名是否包含非法字符（Windows 禁止的字符）
    invalid_chars = r'[<>:"/\\|?*\x00-\x1f]'
    if re.search(invalid_chars, file.filename):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename contains invalid characters"
        )

    # 获取安全的文件名（仅保留文件名部分，移除路径）
    safe_filename = Path(file.filename).name
    if not safe_filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid filename"
        )

    # 获取文件内容
    file_content = await file.read()

    # 验证内容类型
    content_type = file.content_type or "application/octet-stream"

    # 根据文件扩展名修正 content_type（浏览器识别可能不准确）
    filename_lower = safe_filename.lower()
    ext_to_content_type = {
        '.yml': 'application/x-yaml',
        '.yaml': 'application/x-yaml',
        '.json': 'application/json',
        '.md': 'text/markdown',
        '.markdown': 'text/markdown',
        '.txt': 'text/plain',
        '.csv': 'text/csv',
        '.html': 'text/html',
        '.htm': 'text/html',
        '.css': 'text/css',
        '.js': 'application/javascript',
        '.mjs': 'application/javascript',
        '.ts': 'text/typescript',
        '.tsx': 'text/typescript',
        '.py': 'text/x-python',
        '.java': 'text/x-java-source',
        '.c': 'text/x-c',
        '.cpp': 'text/x-c++',
        '.cc': 'text/x-c++',
        '.cxx': 'text/x-c++',
        '.h': 'text/x-c',
        '.hpp': 'text/x-c++',
        '.cs': 'text/x-csharp',
        '.go': 'text/x-go',
        '.rs': 'text/x-rust',
        '.php': 'application/x-httpd-php',
        '.rb': 'text/x-ruby',
        '.sh': 'application/x-sh',
        '.xml': 'application/xml',
        '.sql': 'application/sql',
    }

    # 如果是 application/octet-stream，尝试根据扩展名修正
    if content_type == 'application/octet-stream':
        for ext, correct_type in ext_to_content_type.items():
            if filename_lower.endswith(ext):
                content_type = correct_type
                break

    try:
        metadata = await file_service.upload_file(
            user_email=current_user.email,
            filename=file.filename,
            file_content=file_content,
            content_type=content_type,
        )
        return FileUploadResponse(
            file_id=metadata.file_id,
            filename=metadata.filename,
            file_size=metadata.file_size,
            content_type=metadata.content_type,
            upload_time=metadata.upload_time,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        ) from e
    except Exception as e:
        logger.error(f"Unexpected error uploading file: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to upload file"
        ) from e


@router.get("/", response_model=FileListResponse)
async def list_files(current_user: CurrentUser):
    """获取用户的所有文件列表"""
    try:
        files = await file_service.list_user_files(current_user.email)
        file_responses = [
            FileUploadResponse(
                file_id=f.file_id,
                filename=f.filename,
                file_size=f.file_size,
                content_type=f.content_type,
                upload_time=f.upload_time,
            )
            for f in files
        ]
        return FileListResponse(files=file_responses, total=len(file_responses))
    except Exception as e:
        logger.error(f"Error listing files: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list files"
        ) from e


@router.get("/{file_id}", response_class=StreamingResponse)
async def download_file(current_user: CurrentUser, file_id: str):
    """下载文件"""
    try:
        result = await file_service.download_file(file_id, current_user.email)
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="File not found"
            )

        file_content, metadata = result

        # 返回文件流
        return StreamingResponse(
            iter([file_content]),
            media_type=metadata.content_type,
            headers={
                "Content-Disposition": f'attachment; filename="{metadata.filename}"',
                "Content-Length": str(metadata.file_size),
            },
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error downloading file: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to download file"
        ) from e


@router.delete("/{file_id}", response_model=FileDeleteResponse)
async def delete_file(current_user: CurrentUser, file_id: str):
    """删除文件"""
    try:
        success = await file_service.delete_file(file_id, current_user.email)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="File not found"
            )
        return FileDeleteResponse(detail="File deleted successfully")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting file: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete file"
        ) from e


@router.get("/{file_id}/info", response_model=FileUploadResponse)
async def get_file_info(current_user: CurrentUser, file_id: str):
    """获取文件信息"""
    try:
        metadata = await file_service.get_file_info(file_id, current_user.email)
        if not metadata:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="File not found"
            )
        return FileUploadResponse(
            file_id=metadata.file_id,
            filename=metadata.filename,
            file_size=metadata.file_size,
            content_type=metadata.content_type,
            upload_time=metadata.upload_time,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting file info: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get file info"
        ) from e
