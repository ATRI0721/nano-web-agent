"""Tool API: Manages agent tools."""

from fastapi import APIRouter, Depends, HTTPException, Query, Body

from app.apis.schemas.tool_schema import (
    ToolResponse,
)
from app.core.deps import SessionDep, CurrentUser
from app.core.logger import logger
from app.ai.tools.registry import tool_registry


router = APIRouter(tags=["tool"], prefix="/tool")


# ============================================================================
# Tool Management Endpoints
# ============================================================================


@router.get("/list", response_model=list[ToolResponse])
async def list_tools(
    current_user: CurrentUser,
):
    """
    List all available tools from registry.

    Returns tool definitions in OpenAI function format.
    """
    tool_definitions = tool_registry.tool_definitions

    return [t["function"] for t in tool_definitions]



@router.get("/{tool_name}", response_model=ToolResponse)
async def get_tool(
    tool_name: str,
    current_user: CurrentUser,
):
    """
    Get a specific tool definition by name.

    Returns tool definition in OpenAI function format.
    """
    tool = tool_registry.get(tool_name)
    if not tool:
        raise HTTPException(
            status_code=404,
            detail=f"Tool '{tool_name}' not found"
        )

    return tool.to_schema()["function"]
