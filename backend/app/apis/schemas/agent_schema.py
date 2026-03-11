"""Agent API Schemas - Request and Response models for agent management."""

from pydantic import BaseModel, Field, field_validator


class AgentBase(BaseModel):
    """Base agent schema."""
    name: str = Field(..., description="Agent name")
    description: str = Field(..., description="Agent description")
    system_prompt: str = Field(..., description="System prompt for the agent")
    tool_names: list[str] = Field(default_factory=list, description="List of tool names available to the agent")
    skill_names: list[str] = Field(default_factory=list, description="List of skill names available to the agent")

    @field_validator('name')
    @classmethod
    def validate_name(cls, v: str) -> str:
        if ':' in v:
            raise ValueError("Name cannot contain ':'")
        return v

class AgentResponse(AgentBase):
    """Schema for agent details."""
    pass

class AgentCreate(AgentBase):
    """Schema for creating a new agent."""
    pass

class AgentUpdate(BaseModel):
    """Schema for updating an existing agent."""
    description: str | None = Field(None, description="Agent description")
    system_prompt: str | None = Field(None, description="System prompt for the agent")
    tool_names: list[str] | None = Field(None, description="List of tool names available to the agent")
    skill_names: list[str] | None = Field(None, description="List of skill names available to the agent")


