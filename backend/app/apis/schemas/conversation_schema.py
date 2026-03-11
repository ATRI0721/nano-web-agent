from datetime import datetime
from typing import Optional
import json

from pydantic import BaseModel, Field, field_validator


# ============================================================================
# Message Models
# ============================================================================
class ToolResultBase(BaseModel):
    """Base tool result model"""
    id: str
    content: str

class ToolCallBase(BaseModel):
    """Base tool call model"""
    id: str
    name: str
    arguments: str
    status: str
    tool_result: Optional[ToolResultBase]

class MessageBase(BaseModel):
    """Base message model"""
    id: str
    role: str
    content: str
    tool_calls: list[ToolCallBase] = []

# ============================================================================
# Conversation Models
# ============================================================================
class ConversationBase(BaseModel):
    """Base conversation model"""
    title: str
    agent_name: str
    context_builder_name: str
    meta: dict | None = None

    @field_validator('meta', mode='before')
    @classmethod
    def parse_meta(cls, v):
        """将 JSON 字符串转换为字典"""
        if isinstance(v, str):
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                return {}
        return v or {}
    
class ConversationCreate(BaseModel):
    """Conversation create model"""
    title: str
    agent_name: str = "chat"
    context_builder_name: str = "default"
    meta: dict = Field(default_factory=dict, description="对话元数据,主要为context_provider的参数配置")

class ConversationUpdate(BaseModel):
    """Conversation update model"""
    title: str

class ConversationResponse(ConversationBase):
    """Conversation response model"""
    id: str
    created_at: datetime
    updated_at: datetime

class ConversationWithMessages(ConversationResponse):
    """Conversation with messages model"""
    messages: list[MessageBase] = []