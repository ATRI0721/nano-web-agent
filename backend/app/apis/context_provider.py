"""Context Provider API: Manages context providers (read-only, system built-in only)."""

from fastapi import APIRouter, HTTPException, status

from app.apis.schemas.context_provider_schema import ContextProviderResponse
from app.core.deps import CurrentUser
from app.ai.context.provider.registry import context_provider_registry


router = APIRouter(tags=["context_provider"], prefix="/context-provider")


@router.get("/list", response_model=list[ContextProviderResponse])
async def list_context_providers(
    current_user: CurrentUser,
):
    """获取内置 context provider 列表"""
    return context_provider_registry.infos


@router.get("/{provider_name}", response_model=ContextProviderResponse)
async def get_context_provider(
    provider_name: str,
    current_user: CurrentUser,
):
    """获取内置 context provider 详情"""
    if ":" in provider_name:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid provider name"
        )

    provider = context_provider_registry.get(provider_name)
    if not provider:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Context provider '{provider_name}' not found"
        )

    return provider.info
