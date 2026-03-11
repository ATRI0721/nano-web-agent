"""
FastAPI dependencies for authentication and database sessions.

Provides reusable dependency injection for users, conversations,
sessions, and stream manager using dependency-injector.
"""

from typing import Annotated

from jose import jwt, JWTError, ExpiredSignatureError
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import Session

from app.database.db import get_session_db
from app.database.schema import Conversation, User
from app.core.security import decode_token
from app.application.interfaces.event_bus import IEventBus
from app.application.services.vector_db import VectorDBService
from app.application.services.file import FileService
from app.core.container import container


reusable_oauth2 = OAuth2PasswordBearer(tokenUrl="/api/v1/user/login/password")

SessionDep = Annotated[Session, Depends(get_session_db)]
TokenDep = Annotated[str, Depends(reusable_oauth2)]


def get_current_user(session: SessionDep, token: TokenDep) -> User:
    """
    Get the current authenticated user from JWT token.

    Args:
        session: Database session
        token: JWT access token

    Returns:
        User: The authenticated user

    Raises:
        HTTPException: If token is invalid, user not found, or user is inactive
    """
    try:
        token_data = decode_token(token)
    except (JWTError, ExpiredSignatureError) as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Could not validate credentials",
        ) from e
    user = session.get(User, token_data)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return user

CurrentUser = Annotated[User, Depends(get_current_user)]

def get_current_conversation(session: SessionDep, current_user: CurrentUser, conversation_id: str) -> Conversation:
    """
    Get a conversation by ID, verifying it belongs to the current user.

    Args:
        session: Database session
        current_user: The authenticated user
        conversation_id: The conversation ID to retrieve

    Returns:
        The conversation if found and owned by the user

    Raises:
        HTTPException: If conversation not found (404) or forbidden (403)
    """
    conversation = session.get(Conversation, conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    if current_user.id != conversation.user_id:
        raise HTTPException(status_code=403, detail="Forbidden")
    return conversation

CurrentConversation = Annotated[Conversation, Depends(get_current_conversation)]


def get_event_bus() -> IEventBus:
    """
    获取 event_bus 依赖 (从 DI 容器)

    Returns:
        IEventBus instance

    Raises:
        HTTPException: If service not initialized
    """
    return container.event_bus()

EventBusDep = Annotated[IEventBus, Depends(get_event_bus)]


def get_vector_db_service() -> VectorDBService:
    """
    获取 vector_db_service 依赖 (从 DI 容器)

    Returns:
        VectorDBService instance

    Raises:
        HTTPException: If service not initialized
    """
    return container.vector_db_service()

VectorDBServiceDep = Annotated[VectorDBService, Depends(get_vector_db_service)]


def get_file_service() -> FileService:
    """
    获取 file_service 依赖 (从 DI 容器)

    Returns:
        FileService instance

    Raises:
        HTTPException: If service not initialized
    """
    return container.file_service()

FileServiceDep = Annotated[FileService, Depends(get_file_service)]
