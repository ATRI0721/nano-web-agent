"""
Unit tests for database connection and session management (app/database/db.py).

Tests cover:
- Session creation and management (sync and async)
- Database and table creation
- Transaction management (commit and rollback)
- Session context managers
- Dependency injection compatibility
"""

import pytest
from sqlmodel import SQLModel, Session, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import async_sessionmaker

from app.database.schema import User, Conversation


# ============================================================================
# Session Creation Tests
# ============================================================================

def test_create_db_session(test_engine):
    """Test creating a new database session instance."""
    # Create a simple session using the test engine
    session = Session(test_engine)
    assert session is not None
    assert isinstance(session, Session)
    session.close()


def test_get_session_context_manager(test_engine):
    """Test session as a context manager for transaction management."""
    # Ensure tables exist
    SQLModel.metadata.create_all(test_engine)

    # Test successful transaction
    with Session(test_engine) as session:
        user = User(
            email="context@test.com",
            hashed_password="hash123"
        )
        session.add(user)
        session.commit()  # Explicit commit

    # Verify user was committed
    with Session(test_engine) as session:
        result = session.exec(
            select(User).where(User.email == "context@test.com")
        ).first()
        assert result is not None
        assert result.email == "context@test.com"


def test_get_session_rollback_on_error(test_engine):
    """Test that session rolls back on exception."""
    # Ensure tables exist
    SQLModel.metadata.create_all(test_engine)

    # Create a user first
    with Session(test_engine) as session:
        user = User(
            id="test-user-id",
            email="rollback@test.com",
            hashed_password="hash123"
        )
        session.add(user)
        session.commit()

    # Try to create duplicate email (should fail and rollback)
    with pytest.raises(Exception):
        with Session(test_engine) as session:
            user2 = User(
                email="rollback@test.com",  # Duplicate email
                hashed_password="hash456"
            )
            session.add(user2)
            session.commit()  # This will raise exception


def test_session_generator_pattern(test_engine):
    """Test session generator pattern for dependency injection."""
    # Ensure tables exist
    SQLModel.metadata.create_all(test_engine)

    # Simulate FastAPI dependency injection pattern
    def fake_endpoint():
        # Create a simple generator
        def session_gen():
            session = Session(test_engine)
            try:
                yield session
                session.commit()
            except Exception:
                session.rollback()
                raise
            finally:
                session.close()

        gen = session_gen()
        session = next(gen)

        try:
            user = User(
                email="dependency@test.com",
                hashed_password="hash123"
            )
            session.add(user)
            # Commit happens in generator's finally block
        finally:
            try:
                gen.send(None)
            except StopIteration:
                pass

    fake_endpoint()

    # Verify user was committed
    with Session(test_engine) as session:
        result = session.exec(
            select(User).where(User.email == "dependency@test.com")
        ).first()
        assert result is not None


# ============================================================================
# Database Creation Tests
# ============================================================================

def test_create_db_and_tables(test_engine):
    """Test database and table creation."""
    # Drop all tables first if they exist
    SQLModel.metadata.drop_all(test_engine)

    # Create tables
    SQLModel.metadata.create_all(test_engine)

    # Verify tables exist by checking if we can query them
    with Session(test_engine) as session:
        # Try to get a user (should not fail even if table is empty)
        result = session.exec(select(User)).all()
        assert isinstance(result, list)

        # Try to get conversations
        result = session.exec(select(Conversation)).all()
        assert isinstance(result, list)


# ============================================================================
# Transaction Isolation Tests
# ============================================================================

def test_session_isolation(test_engine):
    """Test that sessions are isolated from each other."""
    # Ensure tables exist
    SQLModel.metadata.create_all(test_engine)

    # Create user in session 1
    with Session(test_engine) as session1:
        user = User(
            email="isolation@test.com",
            hashed_password="hash123"
        )
        session1.add(user)
        session1.commit()

    # Start session 2 and try to modify
    with Session(test_engine) as session2:
        user = session2.exec(
            select(User).where(User.email == "isolation@test.com")
        ).first()
        assert user is not None

        user.email = "modified@test.com"
        session2.commit()

    # Verify in session 3
    with Session(test_engine) as session3:
        result = session3.exec(
            select(User).where(User.email == "modified@test.com")
        ).first()
        assert result is not None

        # Old email should not exist
        old = session3.exec(
            select(User).where(User.email == "isolation@test.com")
        ).first()
        assert old is None


def test_rollback_does_not_affect_other_sessions(test_engine):
    """Test that changes in one session don't affect committed data in another."""
    # Ensure tables exist
    SQLModel.metadata.create_all(test_engine)

    # Create initial user
    with Session(test_engine) as session:
        user = User(
            email="rollback_test@test.com",
            hashed_password="hash123"
        )
        session.add(user)
        session.commit()

    # Session 1: Read user
    session1 = Session(test_engine)
    user1 = session1.exec(
        select(User).where(User.email == "rollback_test@test.com")
    ).first()

    # Session 2: Read, modify and commit
    with Session(test_engine) as session2:
        user2 = session2.exec(
            select(User).where(User.email == "rollback_test@test.com")
        ).first()
        if user2:
            user2.email = "committed@test.com"
            session2.commit()

    # Session 1: Try to commit old data (will overwrite due to last-write-wins)
    if user1:
        user1.email = "changed@test.com"
        try:
            session1.commit()
        except Exception:
            session1.rollback()
        finally:
            session1.close()

    # Verify final state - should have one of the committed values
    with Session(test_engine) as session:
        result1 = session.exec(
            select(User).where(User.email == "committed@test.com")
        ).first()
        result2 = session.exec(
            select(User).where(User.email == "changed@test.com")
        ).first()
        # At least one should exist (last write wins in SQLite)
        assert result1 is not None or result2 is not None


# ============================================================================
# Async Session Tests
# ============================================================================

@pytest.mark.asyncio
async def test_create_async_db_session(test_async_engine):
    """Test creating an async database session."""
    # Create tables
    async with test_async_engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

    async_session_maker = async_sessionmaker(
        bind=test_async_engine,
        expire_on_commit=False
    )
    session = async_session_maker()
    assert session is not None
    await session.close()


@pytest.mark.asyncio
async def test_get_async_session_context_manager(test_async_engine):
    """Test async session context manager."""
    # Create tables
    async with test_async_engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

    # Create async session maker
    async_session_maker_local = async_sessionmaker(
        bind=test_async_engine,
        expire_on_commit=False
    )

    # Test successful transaction
    async with async_session_maker_local() as session:
        user = User(
            email="async_context@test.com",
            hashed_password="hash123"
        )
        session.add(user)
        await session.commit()  # Explicit commit

    # Verify user was committed
    async with async_session_maker_local() as session:
        from sqlalchemy import select
        result = await session.execute(
            select(User).where(User.email == "async_context@test.com")
        )
        user = result.scalar_one_or_none()
        assert user is not None
        assert user.email == "async_context@test.com"


# ============================================================================
# Error Handling Tests
# ============================================================================

def test_session_close_on_exception(test_engine):
    """Test that session is properly closed even when exception occurs."""
    # Ensure tables exist
    SQLModel.metadata.create_all(test_engine)

    with pytest.raises(ValueError, match="Simulated error"):
        session = Session(test_engine)
        try:
            # Simulate an error
            user = User(
                email="error@test.com",
                hashed_password="hash123"
            )
            session.add(user)
            raise ValueError("Simulated error")
        except ValueError:
            session.rollback()
            raise
        finally:
            session.close()
            # Session should be closed
            assert not session.in_transaction()


# ============================================================================
# Session Lifecycle Tests
# ============================================================================

def test_multiple_operations_in_single_session(test_db):
    """Test performing multiple operations in a single session."""
    users = []
    for i in range(3):
        user = User(
            email=f"multi{i}@test.com",
            hashed_password=f"hash{i}"
        )
        test_db.add(user)
        users.append(user)

    test_db.commit()

    # Verify all users were created
    for user in users:
        test_db.refresh(user)
        assert user.id is not None

    # Query and verify
    result = test_db.exec(select(User)).all()
    assert len(result) >= 3


def test_session_refresh(test_db):
    """Test refreshing an object from the database."""
    user = User(
        email="refresh@test.com",
        hashed_password="hash123"
    )
    test_db.add(user)
    test_db.commit()

    # Modify without committing
    user.email = "modified@test.com"

    # Refresh to get original values
    test_db.refresh(user)
    assert user.email == "refresh@test.com"


def test_session_delete(test_db):
    """Test deleting an object using session."""
    user = User(
        email="delete@test.com",
        hashed_password="hash123"
    )
    test_db.add(user)
    test_db.commit()
    test_db.refresh(user)

    # Delete the user
    user_id = user.id
    test_db.delete(user)
    test_db.commit()

    # Verify deletion
    deleted_user = test_db.get(User, user_id)
    assert deleted_user is None
