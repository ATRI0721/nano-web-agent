"""
Shared fixtures and configuration for database tests.

Provides test database setup, session management, and sample data fixtures.
Uses in-memory SQLite database for isolated testing.
"""

import os
import pytest
from sqlmodel import SQLModel, Session, create_engine
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine, async_sessionmaker

from app.database.schema import User, Conversation, Message, ToolCall, ToolResult
from app.core.config import config
from app.apis.schemas.user_schema import UserCreate
from app.apis.schemas.conversation_schema import ConversationCreate
from app.database import crud


# ============================================================================
# Test Database Configuration
# ============================================================================

@pytest.fixture(scope="session")
def test_engine():
    """
    Create a test database engine using in-memory SQLite.

    This fixture is session-scoped, meaning the engine is created once
    and reused across all tests for better performance.
    """
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False}
    )
    return engine


@pytest.fixture(scope="session")
def test_async_engine():
    """
    Create a test async database engine using in-memory SQLite.

    This fixture is session-scoped for better performance.
    """
    async_engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False}
    )
    return async_engine


@pytest.fixture(scope="function")
def test_db(test_engine):
    """
    Create a fresh database for each test function.

    This function-scoped fixture ensures complete isolation between tests
    by creating all tables before each test and dropping them after.
    """
    # Create all tables
    SQLModel.metadata.create_all(test_engine)

    # Provide database connection
    with Session(test_engine) as session:
        yield session

    # Clean up - drop all tables after test
    SQLModel.metadata.drop_all(test_engine)


@pytest.fixture(scope="function")
async def test_async_db(test_async_engine):
    """
    Create a fresh async database for each test function.

    This function-scoped fixture ensures complete isolation between tests.
    """
    # Create all tables
    async with test_async_engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

    # Create async session maker
    async_session_maker = async_sessionmaker(
        bind=test_async_engine,
        expire_on_commit=False
    )

    # Provide database connection
    async with async_session_maker() as session:
        yield session

    # Clean up
    async with test_async_engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.drop_all)


# ============================================================================
# Sample Data Fixtures
# ============================================================================

@pytest.fixture
def sample_user_data():
    """Provide sample user creation data."""
    return UserCreate(
        email="test@example.com",
        password="testpass123"
    )


@pytest.fixture
def sample_user_data_2():
    """Provide second sample user creation data."""
    return UserCreate(
        email="test2@example.com",
        password="testpass456"
    )


@pytest.fixture
def sample_user(test_db, sample_user_data):
    """
    Create and return a sample user in the database.

    This fixture depends on test_db to ensure the user is created
    in the test database.
    """
    user = crud.add_user(sample_user_data, test_db)
    return user


@pytest.fixture
def sample_conversation_data():
    """Provide sample conversation creation data."""
    return ConversationCreate(
        title="Test Conversation",
        agent_name="chat",
        context_builder_name="history_only",
        meta={"param1": "value1"}
    )


@pytest.fixture
def sample_conversation(test_db, sample_user, sample_conversation_data):
    """
    Create and return a sample conversation in the database.

    This fixture depends on sample_user to associate the conversation
    with a valid user.
    """
    conversation = crud.add_conversation(
        sample_user.id,
        sample_conversation_data,
        test_db
    )
    return conversation


@pytest.fixture
def sample_message(test_db, sample_conversation):
    """
    Create and return a sample message in the database.

    This fixture depends on sample_conversation to associate the message
    with a valid conversation.
    """
    message = Message(
        conversation_id=sample_conversation.id,
        role="user",
        content="Hello, this is a test message"
    )
    return crud.add_message(message, test_db)


@pytest.fixture
def sample_tool_call(test_db, sample_message):
    """
    Create and return a sample tool call in the database.

    This fixture depends on sample_message to associate the tool call
    with a valid message.
    """
    tool_call = ToolCall(
        message_id=sample_message.id,
        tool_call_id="call_test_123",
        name="weather",
        arguments='{"location": "Beijing"}'
    )
    test_db.add(tool_call)
    test_db.commit()
    test_db.refresh(tool_call)
    return tool_call


@pytest.fixture
def sample_tool_result(test_db, sample_tool_call):
    """
    Create and return a sample tool result in the database.

    This fixture depends on sample_tool_call to associate the result
    with a valid tool call.
    """
    tool_result = ToolResult(
        tool_call_id=sample_tool_call.id,
        content='{"weather": "sunny", "temperature": 25}'
    )
    test_db.add(tool_result)
    test_db.commit()
    test_db.refresh(tool_result)
    return tool_result


# ============================================================================
# Multiple Records Fixtures
# ============================================================================

@pytest.fixture
def multiple_users(test_db, sample_user_data, sample_user_data_2):
    """
    Create multiple users for testing list operations.

    Returns a list of created users.
    """
    user1 = crud.add_user(sample_user_data, test_db)
    user2 = crud.add_user(sample_user_data_2, test_db)
    return [user1, user2]


@pytest.fixture
def multiple_conversations(test_db, sample_user):
    """
    Create multiple conversations for the same user.

    Returns a list of created conversations.
    """
    conversations = []
    for i in range(3):
        conv_data = ConversationCreate(
            title=f"Conversation {i+1}",
            agent_name="chat",
            context_builder_name="history_only"
        )
        conv = crud.add_conversation(sample_user.id, conv_data, test_db)
        conversations.append(conv)
    return conversations


@pytest.fixture
def multiple_messages(test_db, sample_conversation):
    """
    Create multiple messages in a conversation.

    Returns a list of created messages.
    """
    messages = []
    roles = ["user", "assistant", "user"]
    contents = [
        "Hello",
        "Hi there! How can I help you?",
        "What's the weather like?"
    ]

    for role, content in zip(roles, contents):
        message = Message(
            conversation_id=sample_conversation.id,
            role=role,
            content=content
        )
        msg = crud.add_message(message, test_db)
        messages.append(msg)

    return messages


# ============================================================================
# System User Fixture
# ============================================================================

@pytest.fixture
def system_user(test_db):
    """
    Create a system user in the test database.

    This mimics the system user creation in the actual database initialization.
    """
    system_user = User(
        id=config.SYSTEM_USER_ID,
        email=config.SYSTEM_USER_EMAIL,
        hashed_password="no_password",
        is_active=True
    )
    test_db.add(system_user)
    test_db.commit()
    test_db.refresh(system_user)
    return system_user
