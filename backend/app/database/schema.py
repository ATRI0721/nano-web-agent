from datetime import datetime
from typing import List, Optional, Dict, Any
from sqlalchemy import Column, Text, func, JSON
from sqlmodel import SQLModel, Field, Relationship

from app.core.utils import generate_uuid, get_time

class User(SQLModel, table=True):
    id: str = Field(default_factory=generate_uuid, primary_key=True)
    email: str = Field(max_length=100, index=True, unique=True)
    hashed_password: str = Field(max_length=100)

    created_at: datetime = Field(default_factory=get_time)
    is_active: bool = Field(default=True)

    conversations: List["Conversation"] = Relationship(
        back_populates="user",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )


class Conversation(SQLModel, table=True):
    id: str = Field(default_factory=generate_uuid, primary_key=True)
    title: str = Field(max_length=55, default="新对话")
    agent_name: str = Field(max_length=55, default="chat")
    context_builder_name: str = Field(max_length=55, default="history_only")
    meta: str = Field(max_length=1000, default="{}")

    created_at: datetime = Field(default_factory=get_time)
    # 添加 onupdate 逻辑，使更新时间自动刷新
    updated_at: datetime = Field(
        default_factory=get_time, 
        sa_column_kwargs={"onupdate": func.now()} 
    )

    # 添加 index=True 优化查询性能
    user_id: str = Field(foreign_key="user.id", index=True)
    user: User = Relationship(back_populates="conversations")

    messages: List["Message"] = Relationship(
        back_populates="conversation",
        sa_relationship_kwargs={
            "cascade": "all, delete-orphan",
            "lazy": "selectin"  # 异步环境使用 selectin 加载，避免同步/异步混用问题
        },
    )

class Message(SQLModel, table=True):
    id: str = Field(default_factory=generate_uuid, primary_key=True)
    created_at: datetime = Field(default_factory=get_time)

    role: str = Field(default="user") 
    # 使用 Text 类型支持长文本
    content: str = Field(default="", sa_column=Column(Text))
    status: str = Field(default="success") # pending, success, failed

    conversation_id: str = Field(foreign_key="conversation.id", index=True)
    conversation: Conversation = Relationship(back_populates="messages")

    tool_calls: List["ToolCall"] = Relationship(
        back_populates="message",
        sa_relationship_kwargs={
            "cascade": "all, delete-orphan",
            "lazy": "selectin"  # 异步环境使用 selectin 加载，避免同步/异步混用问题
        },
    )

class ToolCall(SQLModel, table=True):
    id: str = Field(default_factory=generate_uuid, primary_key=True)
    # 这是业务层面的唯一ID (比如 OpenAI 返回的 ID)
    tool_call_id: str = Field(unique=True, index=True) 

    name: str = Field(max_length=55)
    # arguments 可能是较长的 JSON 字符串，用 Text
    arguments: str = Field(sa_column=Column(Text)) 
    
    status: str = Field(default="pending")
    error: Optional[str] = Field(default=None, sa_column=Column(Text))

    created_at: datetime = Field(default_factory=get_time)
    finished_at: Optional[datetime] = Field(default=None)

    message_id: str = Field(foreign_key="message.id", index=True)
    message: Message = Relationship(back_populates="tool_calls")

    tool_result: Optional["ToolResult"] = Relationship(
        back_populates="tool_call",
        sa_relationship_kwargs={
            "uselist": False,
            "cascade": "all, delete-orphan",
            "lazy": "selectin"  # 异步环境使用 selectin 加载
        },
    )

class ToolResult(SQLModel, table=True):
    id: str = Field(default_factory=generate_uuid, primary_key=True)
    
    # ToolResult 应该关联到 ToolCall 的主键 id，而不是业务 ID。
    # 如果需要业务 ID，可以通过 ToolCall 对象获取。
    tool_call_id: str = Field(foreign_key="toolcall.id", unique=True, index=True)
    
    content: str = Field(sa_column=Column(Text))

    created_at: datetime = Field(default_factory=get_time)

    tool_call: ToolCall = Relationship(
        back_populates="tool_result",
        sa_relationship_kwargs={"uselist": False},
    )
