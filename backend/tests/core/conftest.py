"""
Shared fixtures for core layer tests

Provides common fixtures for testing core utilities, dependencies,
and configuration.
"""

import pytest
from sqlmodel import SQLModel, Session, create_engine
from app.database.schema import User, Conversation


# ============================================================================
# Test Database Configuration
# ============================================================================

@pytest.fixture(scope="function")
def db_session():
    """
    Create a fresh database session for each test function.

    This function-scoped fixture ensures complete isolation between tests
    by creating all tables before each test and dropping them after.
    Uses in-memory SQLite for fast, isolated testing.
    """
    # Create test engine with in-memory SQLite
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False}
    )

    # Create all tables
    SQLModel.metadata.create_all(engine)

    # Provide database session
    with Session(engine) as session:
        yield session

    # Clean up - drop all tables after test
    SQLModel.metadata.drop_all(engine)


# ============================================================================
# User Fixtures
# ============================================================================

@pytest.fixture
def active_user(db_session: Session):
    """Create an active test user."""
    user = User(
        id="test-active-user-123",
        email="active@example.com",
        hashed_password="hashed_password",
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def inactive_user(db_session: Session):
    """Create an inactive test user."""
    user = User(
        id="test-inactive-user-456",
        email="inactive@example.com",
        hashed_password="hashed_password",
        is_active=False,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def multiple_users(db_session: Session):
    """Create multiple test users."""
    users = []
    for i in range(3):
        user = User(
            id=f"test-multi-user-{i}",
            email=f"multi{i}@example.com",
            hashed_password="hashed_password",
            is_active=True,
        )
        db_session.add(user)
        users.append(user)

    db_session.commit()
    for user in users:
        db_session.refresh(user)

    return users


# ============================================================================
# Conversation Fixtures
# ============================================================================

@pytest.fixture
def conversation(db_session: Session, active_user: User):
    """Create a test conversation associated with active_user."""
    conversation = Conversation(
        id="test-conv-123",
        title="Test Conversation",
        agent_name="chat",
        context_builder_name="history_only",
        user_id=active_user.id,
    )
    db_session.add(conversation)
    db_session.commit()
    db_session.refresh(conversation)
    return conversation


@pytest.fixture
def multiple_conversations(db_session: Session, active_user: User):
    """Create multiple test conversations for the same user."""
    conversations = []
    for i in range(3):
        conv = Conversation(
            id=f"test-conv-{i}",
            title=f"Conversation {i}",
            agent_name="chat",
            context_builder_name="history_only",
            user_id=active_user.id,
        )
        db_session.add(conv)
        conversations.append(conv)

    db_session.commit()
    for conv in conversations:
        db_session.refresh(conv)

    return conversations


@pytest.fixture
def conversation_with_different_user(db_session: Session, multiple_users):
    """Create conversations for different users to test permission checks."""
    user1, user2, user3 = multiple_users

    # Create conversation for user1
    conv1 = Conversation(
        id="test-conv-user1",
        title="User1 Conversation",
        agent_name="chat",
        context_builder_name="history_only",
        user_id=user1.id,
    )
    db_session.add(conv1)

    # Create conversation for user2
    conv2 = Conversation(
        id="test-conv-user2",
        title="User2 Conversation",
        agent_name="chat",
        context_builder_name="history_only",
        user_id=user2.id,
    )
    db_session.add(conv2)

    db_session.commit()
    db_session.refresh(conv1)
    db_session.refresh(conv2)

    return {
        "user1": (user1, conv1),
        "user2": (user2, conv2),
        "user3": (user3, None),  # user3 has no conversation
    }
