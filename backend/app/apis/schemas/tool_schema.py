"""Tool API Schemas - Request and Response models for tool management."""

from typing import Any, Optional
from pydantic import BaseModel, Field


class ToolBase(BaseModel):
    """Base tool schema."""
    name: str = Field(..., description="Tool name")
    description: str = Field(..., description="Tool description")
    parameters: dict[str, Any] = Field(default_factory=dict, description="Tool parameters JSON schema")


class ToolResponse(ToolBase):
    """Schema for tool response."""
    pass


