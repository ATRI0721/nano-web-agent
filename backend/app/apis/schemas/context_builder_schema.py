"""Context Builder API Schemas - Request and Response models for context builder management."""

from typing import Dict, Any

from pydantic import BaseModel, Field, field_validator


class ContextBuilderBase(BaseModel):
    """Base context builder schema."""
    name: str = Field(..., description="Context builder name")
    description: str = Field(..., description="Context builder description")
    provider_names: list[str] = Field(default_factory=list, description="List of provider names available to the context builder")
    provider_configs: Dict[str, Dict[str, Any]] = Field(default_factory=dict, description="Provider-specific parameter configurations")

    @field_validator('name')
    @classmethod
    def validate_name(cls, v: str) -> str:
        if ':' in v:
            raise ValueError("Name cannot contain ':'")
        return v


class ContextBuilderResponse(ContextBuilderBase):
    """Schema for context builder details."""
    pass


class ContextBuilderCreate(ContextBuilderBase):
    """Schema for creating a new context builder."""
    pass


class ContextBuilderUpdate(BaseModel):
    """Schema for updating an existing context builder."""
    description: str | None = Field(None, description="Context builder description")
    provider_names: list[str] | None = Field(None, description="List of provider names available to the context builder")
    provider_configs: Dict[str, Dict[str, Any]] | None = Field(None, description="Provider-specific parameter configurations")

