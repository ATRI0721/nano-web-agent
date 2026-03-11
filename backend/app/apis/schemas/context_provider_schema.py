"""Context Provider API Schemas - Response models for context provider."""

from pydantic import BaseModel, Field


class ContextProviderResponse(BaseModel):
    """Schema for context provider details."""
    name: str = Field(..., description="Context provider name")
    description: str = Field(..., description="Context provider description")
    parameters: dict = Field(..., description="Context provider parameters")