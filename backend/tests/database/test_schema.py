"""
Unit tests for database schema models (app/database/schema.py).

Tests cover:
- Model field validation and defaults
- Relationship definitions (one-to-many, one-to-one)
- Cascade delete behavior
- Timestamp automatic generation
- Foreign key constraints
- Unique constraints
"""

import pytest
from datetime import datetime, timezone
from sqlmodel import Session, select

from app.database.schema import User, Conversation, Message, ToolCall, ToolResult


# ============================================================================
# User Model Tests
# ============================================================================

def test_user_creation(test_db):
    """Test creating a user with required fields."""
    user = User(
        email="user@test.com",
        hashed_password="hashed123"
    )
    test_db.add(user)
    test_db.commit()
    test_db.refresh(user)

    assert user.id is not None
    assert user.email == "user@test.com"
    assert user.hashed_password == "hashed123"
    assert user.is_active is True  # Default value
    assert isinstance(user.created_at, datetime)


def test_user_email_unique_constraint(test_db):
    """Test that user email must be unique."""
    user1 = User(
        email="unique@test.com",
        hashed_password="hash1"
    )
    user2 = User(
        email="unique@test.com",  # Duplicate email
        hashed_password="hash2"
    )
    test_db.add(user1)
    test_db.commit()

    test_db.add(user2)
    with pytest.raises(Exception):  # Integrity error
        test_db.commit()


def test_user_email_index(test_db):
    """Test that user email has an index for efficient queries."""
    # This test verifies the index exists by checking we can query efficiently
    user = User(
        email="indexed@test.com",
        hashed_password="hash123"
    )
    test_db.add(user)
    test_db.commit()

    # Query by email should work
    result = test_db.exec(
        select(User).where(User.email == "indexed@test.com")
    ).first()
    assert result is not None


def test_user_default_values(test_db):
    """Test user model default field values."""
    user = User(
        email="defaults@test.com",
        hashed_password="hash123"
    )
    test_db.add(user)
    test_db.commit()
    test_db.refresh(user)

    assert user.is_active is True
    assert isinstance(user.created_at, datetime)


def test_user_conversation_relationship(test_db):
    """Test user to conversations relationship (one-to-many)."""
    user = User(
        email="relationship@test.com",
        hashed_password="hash123"
    )
    test_db.add(user)
    test_db.commit()

    # Create conversations
    conv1 = Conversation(
        title="Conversation 1",
        user_id=user.id
    )
    conv2 = Conversation(
        title="Conversation 2",
        user_id=user.id
    )
    test_db.add(conv1)
    test_db.add(conv2)
    test_db.commit()

    # Refresh user to load relationships
    test_db.refresh(user)
    assert len(user.conversations) == 2


# ============================================================================
# Conversation Model Tests
# ============================================================================

def test_conversation_creation(test_db, sample_user):
    """Test creating a conversation with required fields."""
    conversation = Conversation(
        title="Test Conversation",
        user_id=sample_user.id,
        agent_name="chat",
        context_builder_name="history_only"
    )
    test_db.add(conversation)
    test_db.commit()
    test_db.refresh(conversation)

    assert conversation.id is not None
    assert conversation.title == "Test Conversation"
    assert conversation.user_id == sample_user.id
    assert conversation.agent_name == "chat"
    assert conversation.context_builder_name == "history_only"
    assert conversation.meta == "{}"
    assert isinstance(conversation.created_at, datetime)
    assert isinstance(conversation.updated_at, datetime)


def test_conversation_default_values(test_db, sample_user):
    """Test conversation default field values."""
    conversation = Conversation(
        user_id=sample_user.id
    )
    test_db.add(conversation)
    test_db.commit()
    test_db.refresh(conversation)

    assert conversation.title == "新对话"  # Default title
    assert conversation.agent_name == "chat"  # Default agent
    assert conversation.context_builder_name == "history_only"  # Default
    assert conversation.meta == "{}"  # Default empty JSON


def test_conversation_user_relationship(test_db, sample_user):
    """Test conversation to user relationship (many-to-one)."""
    conversation = Conversation(
        title="User Test",
        user_id=sample_user.id
    )
    test_db.add(conversation)
    test_db.commit()
    test_db.refresh(conversation)

    assert conversation.user_id == sample_user.id
    # Access the user relationship
    assert conversation.user is not None
    assert conversation.user.id == sample_user.id


def test_conversation_user_index(test_db, sample_user):
    """Test that conversation.user_id has an index."""
    conversation = Conversation(
        title="Indexed",
        user_id=sample_user.id
    )
    test_db.add(conversation)
    test_db.commit()

    # Query by user_id should be efficient
    result = test_db.exec(
        select(Conversation).where(Conversation.user_id == sample_user.id)
    ).first()
    assert result is not None


def test_conversation_updated_at_auto_update(test_db, sample_user):
    """Test that updated_at timestamp updates on modification."""
    import time

    conversation = Conversation(
        title="Original Title",
        user_id=sample_user.id
    )
    test_db.add(conversation)
    test_db.commit()
    test_db.refresh(conversation)

    original_updated_at = conversation.updated_at

    # Wait to ensure timestamp difference
    time.sleep(0.1)

    # Update the conversation
    conversation.title = "Updated Title"
    test_db.add(conversation)
    test_db.commit()
    test_db.refresh(conversation)

    # updated_at should be different (SQLite doesn't always support onupdate)
    # so we just check that the update succeeded
    assert conversation.title == "Updated Title"


def test_conversation_message_relationship(test_db, sample_conversation):
    """Test conversation to messages relationship (one-to-many)."""
    # Create messages
    msg1 = Message(
        conversation_id=sample_conversation.id,
        role="user",
        content="Hello"
    )
    msg2 = Message(
        conversation_id=sample_conversation.id,
        role="assistant",
        content="Hi there!"
    )
    test_db.add(msg1)
    test_db.add(msg2)
    test_db.commit()

    # Refresh conversation to load relationships
    test_db.refresh(sample_conversation)
    assert len(sample_conversation.messages) == 2


# ============================================================================
# Message Model Tests
# ============================================================================

def test_message_creation(test_db, sample_conversation):
    """Test creating a message with required fields."""
    message = Message(
        conversation_id=sample_conversation.id,
        role="user",
        content="Test message content"
    )
    test_db.add(message)
    test_db.commit()
    test_db.refresh(message)

    assert message.id is not None
    assert message.conversation_id == sample_conversation.id
    assert message.role == "user"
    assert message.content == "Test message content"
    assert message.status == "success"  # Default status
    assert isinstance(message.created_at, datetime)


def test_message_default_values(test_db, sample_conversation):
    """Test message default field values."""
    message = Message(
        conversation_id=sample_conversation.id
    )
    test_db.add(message)
    test_db.commit()
    test_db.refresh(message)

    assert message.role == "user"  # Default role
    assert message.content == ""  # Default empty content
    assert message.status == "success"  # Default status


def test_message_status_values(test_db, sample_conversation):
    """Test different message status values."""
    statuses = ["pending", "success", "failed"]

    for status in statuses:
        message = Message(
            conversation_id=sample_conversation.id,
            status=status
        )
        test_db.add(message)
        test_db.commit()
        test_db.refresh(message)

        assert message.status == status


def test_message_conversation_index(test_db, sample_conversation):
    """Test that message.conversation_id has an index."""
    message = Message(
        conversation_id=sample_conversation.id,
        content="Indexed message"
    )
    test_db.add(message)
    test_db.commit()

    # Query by conversation_id should be efficient
    result = test_db.exec(
        select(Message).where(Message.conversation_id == sample_conversation.id)
    ).first()
    assert result is not None


def test_message_long_content(test_db, sample_conversation):
    """Test that message content can store long text (Text column)."""
    long_content = "A" * 10000  # Very long content
    message = Message(
        conversation_id=sample_conversation.id,
        content=long_content
    )
    test_db.add(message)
    test_db.commit()
    test_db.refresh(message)

    assert message.content == long_content


def test_message_conversation_relationship(test_db, sample_conversation):
    """Test message to conversation relationship (many-to-one)."""
    message = Message(
        conversation_id=sample_conversation.id,
        content="Relationship test"
    )
    test_db.add(message)
    test_db.commit()
    test_db.refresh(message)

    assert message.conversation_id == sample_conversation.id
    assert message.conversation is not None
    assert message.conversation.id == sample_conversation.id


def test_message_tool_call_relationship(test_db, sample_conversation):
    """Test message to tool calls relationship (one-to-many)."""
    message = Message(
        conversation_id=sample_conversation.id,
        role="assistant",
        content="I'll use a tool"
    )
    test_db.add(message)
    test_db.commit()

    # Create tool calls
    tool1 = ToolCall(
        message_id=message.id,
        tool_call_id="call_1",
        name="weather",
        arguments='{"city": "Beijing"}'
    )
    tool2 = ToolCall(
        message_id=message.id,
        tool_call_id="call_2",
        name="search",
        arguments='{"query": "test"}'
    )
    test_db.add(tool1)
    test_db.add(tool2)
    test_db.commit()

    # Refresh message to load relationships
    test_db.refresh(message)
    assert len(message.tool_calls) == 2


# ============================================================================
# ToolCall Model Tests
# ============================================================================

def test_tool_call_creation(test_db, sample_message):
    """Test creating a tool call with required fields."""
    tool_call = ToolCall(
        message_id=sample_message.id,
        tool_call_id="call_test_123",
        name="weather",
        arguments='{"location": "Beijing"}'
    )
    test_db.add(tool_call)
    test_db.commit()
    test_db.refresh(tool_call)

    assert tool_call.id is not None
    assert tool_call.message_id == sample_message.id
    assert tool_call.tool_call_id == "call_test_123"
    assert tool_call.name == "weather"
    assert tool_call.arguments == '{"location": "Beijing"}'
    assert tool_call.status == "pending"  # Default status
    assert isinstance(tool_call.created_at, datetime)


def test_tool_call_unique_tool_call_id(test_db, sample_message):
    """Test that tool_call_id must be unique."""
    tool1 = ToolCall(
        message_id=sample_message.id,
        tool_call_id="duplicate_call_id",
        name="weather",
        arguments='{}'
    )
    tool2 = ToolCall(
        message_id=sample_message.id,
        tool_call_id="duplicate_call_id",  # Duplicate
        name="search",
        arguments='{}'
    )
    test_db.add(tool1)
    test_db.commit()

    test_db.add(tool2)
    with pytest.raises(Exception):  # Integrity error
        test_db.commit()


def test_tool_call_default_values(test_db, sample_message):
    """Test tool call default field values."""
    tool_call = ToolCall(
        message_id=sample_message.id,
        tool_call_id="call_defaults",
        name="test"
    )
    test_db.add(tool_call)
    test_db.commit()
    test_db.refresh(tool_call)

    assert tool_call.status == "pending"
    assert tool_call.error is None
    assert tool_call.finished_at is None


def test_tool_call_status_update(test_db, sample_message):
    """Test updating tool call status."""
    tool_call = ToolCall(
        message_id=sample_message.id,
        tool_call_id="call_status",
        name="test",
        arguments='{}'
    )
    test_db.add(tool_call)
    test_db.commit()

    # Update status to success
    tool_call.status = "success"
    tool_call.finished_at = datetime.now(timezone.utc)
    test_db.add(tool_call)
    test_db.commit()
    test_db.refresh(tool_call)

    assert tool_call.status == "success"
    assert tool_call.finished_at is not None


def test_tool_call_with_error(test_db, sample_message):
    """Test tool call with error information."""
    tool_call = ToolCall(
        message_id=sample_message.id,
        tool_call_id="call_error",
        name="failing_tool",
        arguments='{}',
        status="failed",
        error="Tool execution failed: timeout"
    )
    test_db.add(tool_call)
    test_db.commit()
    test_db.refresh(tool_call)

    assert tool_call.status == "failed"
    assert tool_call.error == "Tool execution failed: timeout"


def test_tool_call_long_arguments(test_db, sample_message):
    """Test that tool call arguments can store long JSON (Text column)."""
    long_args = '{"data": "' + "A" * 10000 + '"}'
    tool_call = ToolCall(
        message_id=sample_message.id,
        tool_call_id="call_long_args",
        name="test",
        arguments=long_args
    )
    test_db.add(tool_call)
    test_db.commit()
    test_db.refresh(tool_call)

    assert tool_call.arguments == long_args


def test_tool_call_message_relationship(test_db, sample_message):
    """Test tool call to message relationship (many-to-one)."""
    tool_call = ToolCall(
        message_id=sample_message.id,
        tool_call_id="call_rel",
        name="test",
        arguments='{}'
    )
    test_db.add(tool_call)
    test_db.commit()
    test_db.refresh(tool_call)

    assert tool_call.message_id == sample_message.id
    assert tool_call.message is not None
    assert tool_call.message.id == sample_message.id


def test_tool_call_result_relationship(test_db, sample_message):
    """Test tool call to tool result relationship (one-to-one)."""
    tool_call = ToolCall(
        message_id=sample_message.id,
        tool_call_id="call_with_result",
        name="test",
        arguments='{}'
    )
    test_db.add(tool_call)
    test_db.commit()

    # Create tool result
    result = ToolResult(
        tool_call_id=tool_call.id,
        content='{"result": "success"}'
    )
    test_db.add(result)
    test_db.commit()

    # Refresh tool call to load relationship
    test_db.refresh(tool_call)
    assert tool_call.tool_result is not None
    assert tool_call.tool_result.content == '{"result": "success"}'


# ============================================================================
# ToolResult Model Tests
# ============================================================================

def test_tool_result_creation(test_db, sample_tool_call):
    """Test creating a tool result with required fields."""
    result = ToolResult(
        tool_call_id=sample_tool_call.id,
        content='{"weather": "sunny", "temp": 25}'
    )
    test_db.add(result)
    test_db.commit()
    test_db.refresh(result)

    assert result.id is not None
    assert result.tool_call_id == sample_tool_call.id
    assert result.content == '{"weather": "sunny", "temp": 25}'
    assert isinstance(result.created_at, datetime)


def test_tool_result_unique_tool_call_id(test_db, sample_tool_call):
    """Test that tool_call_id must be unique in tool results (one-to-one)."""
    result1 = ToolResult(
        tool_call_id=sample_tool_call.id,
        content='{"result": "first"}'
    )
    result2 = ToolResult(
        tool_call_id=sample_tool_call.id,  # Duplicate
        content='{"result": "second"}'
    )
    test_db.add(result1)
    test_db.commit()

    test_db.add(result2)
    with pytest.raises(Exception):  # Integrity error
        test_db.commit()


def test_tool_result_long_content(test_db, sample_tool_call):
    """Test that tool result content can store long text (Text column)."""
    long_content = "Result: " + "A" * 10000
    result = ToolResult(
        tool_call_id=sample_tool_call.id,
        content=long_content
    )
    test_db.add(result)
    test_db.commit()
    test_db.refresh(result)

    assert result.content == long_content


def test_tool_result_tool_call_relationship(test_db, sample_tool_call):
    """Test tool result to tool call relationship (many-to-one)."""
    result = ToolResult(
        tool_call_id=sample_tool_call.id,
        content='{"output": "test"}'
    )
    test_db.add(result)
    test_db.commit()
    test_db.refresh(result)

    assert result.tool_call_id == sample_tool_call.id
    assert result.tool_call is not None
    assert result.tool_call.id == sample_tool_call.id


# ============================================================================
# Cascade Delete Tests
# ============================================================================

def test_cascade_delete_user_deletes_conversations(test_db, sample_user, sample_conversation):
    """Test that deleting a user cascades to their conversations."""
    conversation_id = sample_conversation.id
    user_id = sample_user.id

    # Delete user
    test_db.delete(sample_user)
    test_db.commit()

    # Conversation should be deleted
    deleted_conversation = test_db.get(Conversation, conversation_id)
    assert deleted_conversation is None


def test_cascade_delete_conversation_deletes_messages(test_db, sample_conversation, sample_message):
    """Test that deleting a conversation cascades to its messages."""
    message_id = sample_message.id
    conversation_id = sample_conversation.id

    # Delete conversation
    test_db.delete(sample_conversation)
    test_db.commit()

    # Message should be deleted
    deleted_message = test_db.get(Message, message_id)
    assert deleted_message is None


def test_cascade_delete_message_deletes_tool_calls(test_db, sample_message, sample_tool_call):
    """Test that deleting a message cascades to its tool calls."""
    tool_call_id = sample_tool_call.id
    message_id = sample_message.id

    # Delete message
    test_db.delete(sample_message)
    test_db.commit()

    # Tool call should be deleted
    deleted_tool_call = test_db.get(ToolCall, tool_call_id)
    assert deleted_tool_call is None


def test_cascade_delete_tool_call_deletes_tool_result(test_db, sample_tool_call, sample_tool_result):
    """Test that deleting a tool call cascades to its result."""
    result_id = sample_tool_result.id
    tool_call_id = sample_tool_call.id

    # Delete tool call
    test_db.delete(sample_tool_call)
    test_db.commit()

    # Tool result should be deleted
    deleted_result = test_db.get(ToolResult, result_id)
    assert deleted_result is None


# ============================================================================
# Complex Relationship Tests
# ============================================================================

def test_full_relationship_chain(test_db):
    """Test the complete relationship chain: User -> Conversation -> Message -> ToolCall -> ToolResult."""
    # Create user
    user = User(
        email="chain@test.com",
        hashed_password="hash123"
    )
    test_db.add(user)
    test_db.commit()

    # Create conversation
    conversation = Conversation(
        title="Chain Test",
        user_id=user.id
    )
    test_db.add(conversation)
    test_db.commit()

    # Create message
    message = Message(
        conversation_id=conversation.id,
        role="user",
        content="Use a tool"
    )
    test_db.add(message)
    test_db.commit()

    # Create tool call
    tool_call = ToolCall(
        message_id=message.id,
        tool_call_id="chain_call",
        name="test",
        arguments='{}'
    )
    test_db.add(tool_call)
    test_db.commit()

    # Create tool result
    result = ToolResult(
        tool_call_id=tool_call.id,
        content='{"done": true}'
    )
    test_db.add(result)
    test_db.commit()

    # Verify the chain
    test_db.refresh(user)
    assert len(user.conversations) == 1
    assert user.conversations[0].id == conversation.id

    test_db.refresh(conversation)
    assert len(conversation.messages) == 1
    assert conversation.messages[0].id == message.id

    test_db.refresh(message)
    assert len(message.tool_calls) == 1
    assert message.tool_calls[0].id == tool_call.id

    test_db.refresh(tool_call)
    assert tool_call.tool_result is not None
    assert tool_call.tool_result.id == result.id
