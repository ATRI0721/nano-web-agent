"""Database CRUD operations."""

import json
from typing import Optional, List

from fastapi import HTTPException
from sqlmodel import Session, select

from app.apis.schemas.conversation_schema import ConversationCreate
from app.database.schema import User, Conversation, Message, ToolCall, ToolResult
from app.apis.schemas.user_schema import UserCreate
from app.core.utils import generate_uuid
from app.core.logger import logger
from app.core.security import get_password_hash, verify_password


# ============================================================================
# User Operations
# ============================================================================

def add_user(user_data: UserCreate, session: Session) -> Optional[User]:
    """
    Add a new user to the database.

    Args:
        user_data: User creation data
        session: Database session

    Returns:
        Created user or None if email already exists
    """
    existing = get_user_by_email(user_data.email, session)

    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    # Create new user
    new_user = User(
        email=user_data.email,
        hashed_password=get_password_hash(user_data.password),
    )

    session.add(new_user)
    session.commit()
    session.refresh(new_user)

    logger.info(f"Created new user: {new_user.email}")
    return new_user

def get_user_by_email(email: str, session: Session) -> Optional[User]:
    """
    Get user by email.

    Args:
        email: User email
        session: Database session

    Returns:
        User or None
    """
    user = session.exec(select(User).where(User.email == email)).first()

    return user


def delete_user(user: User, session: Session) -> None:
    """
    Delete a user.

    Args:
        user: User to delete
        session: Database session
    """
    user_id = user.id
    session.delete(user)
    session.commit()

    logger.info(f"Deleted user: {user_id}")


# ============================================================================
# Conversation Operations
# ============================================================================

def add_conversation(user_id: str, conv: ConversationCreate, session: Session) -> Conversation:
    conversation = Conversation(
        title=conv.title,
        user_id=user_id,
        agent_name=conv.agent_name,
        context_builder_name=conv.context_builder_name,
        meta=json.dumps(conv.meta)
    )

    session.add(conversation)
    session.commit()
    session.refresh(conversation)

    logger.info(f"Created conversation: {conversation.id}")
    return conversation

def delete_conversation(conversation: Conversation, session: Session) -> None:
    """
    Delete a conversation.

    Args:
        conversation: Conversation to delete
        session: Database session
    """
    conversation_id = conversation.id
    session.delete(conversation)

    logger.info(f"Deleted conversation: {conversation_id}")

def update_conversation_title(conversation: Conversation, title: str, session: Session) -> Conversation:
    """
    Update conversation title.

    Args:
        conversation: Conversation to update
        title: New title
        session: Database session

    Returns:
        Updated conversation
    """
    conversation.title = title
    session.add(conversation)
    session.commit()
    session.refresh(conversation)

    logger.info(f"Updated conversation title: {conversation.id}")
    return conversation

def delete_all_conversations(user: User, session: Session) -> None:
    """
    Delete all conversations for a user.

    Args:
        user: User whose conversations to delete
        session: Database session
    """
    user.conversations.clear()
    session.add(user)
    session.commit()
    
# ============================================================================
# Message Operations
# ============================================================================

def add_message(message: Message, session: Session) -> Message:
    """
    Add a new message.

    Args:
        message: Message object to add
        session: Database session

    Returns:
        Created message
    """
    session.add(message)
    session.commit()
    session.refresh(message)

    logger.debug(f"Created message: {message.id}")
    return message

def get_message(message_id: str, session: Session):
    """
    Get message by ID.

    Args:
        message_id: Message ID
        session: Database session

    Returns:
        Message or None
    """
    message = session.get(Message, message_id)

    return message
