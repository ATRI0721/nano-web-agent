"""Context Builder API: Manages context builders."""

from typing import Any

from fastapi import APIRouter, HTTPException, status

from app.apis.schemas.context_builder_schema import (
    ContextBuilderResponse,
    ContextBuilderCreate,
    ContextBuilderUpdate,
)
from app.core.container import container
from app.core.deps import CurrentUser
from app.core.logger import logger
from app.ai.context.builder.registry import context_builder_registry
from app.ai.repository.context_builder import context_builder_repository
from app.database.schema import User


# 硬编码的服务器注入参数列表
_SERVER_INJECTED_PARAMS = ["user_email"]


async def inject_server_params(meta: dict[str, Any], current_user: User) -> dict[str, Any]:
    """
    注入服务器提供的参数，覆盖客户端传来的值。

    Args:
        meta: 原始 meta
        current_user: 当前认证用户

    Returns:
        注入后的 meta
    """
    result = meta.copy()

    # 注入 user_email
    if "user_email" in _SERVER_INJECTED_PARAMS:
        result["user_email"] = current_user.email

    return result


async def validate_meta_params(meta: dict[str, Any]) -> list[str]:
    """
    验证 meta 中的参数。

    Args:
        meta: 要验证的 meta

    Returns:
        错误列表（空表示验证通过）
    """
    errors = []

    # 验证 rag_collection_name
    collection_name = meta.get("rag_collection_name")
    if collection_name:
        user_email = meta.get("user_email")
        if not user_email:
            errors.append("user_email is required for rag_collection_name validation")
        else:
            try:
                vector_db = container.vector_db_service()
                exists = await vector_db.collection_exists(user_email, collection_name)
                if not exists:
                    errors.append(f"Collection '{collection_name}' does not exist")
            except Exception as e:
                errors.append(f"Failed to validate collection: {str(e)}")

    return errors


router = APIRouter(tags=["context_builder"], prefix="/context-builder")


@router.get("/list", response_model=list[ContextBuilderResponse])
async def list_context_builders(
    current_user: CurrentUser,
):
    """获取内置 context builder 列表"""
    return context_builder_registry.infos


@router.get("/builtin/{builder_name}", response_model=ContextBuilderResponse)
async def get_builtin_context_builder(
    builder_name: str,
    current_user: CurrentUser,
):
    """获取内置 context builder 详情"""
    if not context_builder_registry.has(builder_name):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Context builder '{builder_name}' not found"
        )

    builder = context_builder_registry.get(builder_name)
    return builder.info # type: ignore


@router.get("/my", response_model=list[ContextBuilderResponse])
async def list_my_context_builders(
    current_user: CurrentUser,
):
    """获取当前用户创建的 context builder 列表"""
    builders = await context_builder_repository.list_context_builders(current_user.email)
    return [ContextBuilderResponse(**builder) for builder in builders]


@router.get("/my/{builder_name}", response_model=ContextBuilderResponse)
async def get_my_context_builder(
    builder_name: str,
    current_user: CurrentUser,
):
    """获取当前用户创建的 context builder 详情"""
    builder = await context_builder_repository.get_context_builder(current_user.email, builder_name)
    if not builder:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Context builder '{builder_name}' not found"
        )
    return ContextBuilderResponse(**builder)


@router.post("/my", response_model=ContextBuilderResponse, status_code=status.HTTP_201_CREATED)
async def create_context_builder(
    builder_data: ContextBuilderCreate,
    current_user: CurrentUser,
):
    """创建新的自定义 context builder"""
    # 检查 context builder 名称是否已存在
    existing = await context_builder_repository.get_context_builder(current_user.email, builder_data.name)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Context builder '{builder_data.name}' already exists"
        )

    # 构建配置
    try:
        config = {
            "name": builder_data.name,
            "description": builder_data.description,
            "provider_names": builder_data.provider_names,
            "provider_configs": builder_data.provider_configs,
        }
        await context_builder_repository.save_context_builder(current_user.email, builder_data.name, config)
        logger.info(f"User '{current_user.email}' created context builder '{builder_data.name}'")
        return ContextBuilderResponse(**config)
        
    except Exception as e:
        logger.error(f"Failed to create context builder: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create context builder"
        )


@router.put("/my/{builder_name}", response_model=ContextBuilderResponse)
async def update_context_builder(
    builder_name: str,
    builder_data: ContextBuilderUpdate,
    current_user: CurrentUser,
):
    """更新自定义 context builder"""
    # 检查 context builder 是否存在
    existing = await context_builder_repository.get_context_builder(current_user.email, builder_name)
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Context builder '{builder_name}' not found"
        )

    # 构建更新后的配置
    config = {
        "name": builder_name,
        "description": builder_data.description if builder_data.description is not None else existing["description"],
        "provider_names": builder_data.provider_names if builder_data.provider_names is not None else existing["provider_names"],
        "provider_configs": builder_data.provider_configs if builder_data.provider_configs is not None else existing.get("provider_configs", {}),
    }

    try:
        await context_builder_repository.update_context_builder(current_user.email, builder_name, config)
        logger.info(f"User '{current_user.email}' updated context builder '{builder_name}'")
        return ContextBuilderResponse(**config)
    except Exception as e:
        logger.error(f"Failed to update context builder: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update context builder"
        )


@router.delete("/my/{builder_name}")
async def delete_context_builder(
    builder_name: str,
    current_user: CurrentUser,
):
    """删除自定义 context builder"""
    success = await context_builder_repository.delete_context_builder(current_user.email, builder_name)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Context builder '{builder_name}' not found"
        )

    logger.info(f"User '{current_user.email}' deleted context builder '{builder_name}'")
    return {"detail": f"Context builder '{builder_name}' deleted"}