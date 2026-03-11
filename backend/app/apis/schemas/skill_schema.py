"""Skill API Schemas - Request and Response models for skill management."""

from typing import Any, Optional
from pydantic import BaseModel, Field


class SkillBase(BaseModel):
    """Base skill schema."""
    name: str = Field(..., description="Skill name")
    description: str = Field(..., description="Skill description")
    content: str = Field(..., description="Skill markdown content")


class SkillResponse(SkillBase):
    """Schema for skill response."""
    metadata: dict[str, Any] = Field(default_factory=dict, description="Skill metadata from frontmatter")
