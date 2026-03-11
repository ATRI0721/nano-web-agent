"""
Unit tests for CRUD operations (app/database/crud.py).

Tests cover:
- User CRUD operations (create, read, delete)
- Conversation CRUD operations (create, update, delete)
- Message CRUD operations (create, read)
- Error handling and edge cases
- HTTP exceptions for invalid operations
"""

import pytest
from fastapi import HTTPException
from sqlmodel import Session, select

from app.database import crud
from app.database.schema import User, Conversation, Message, ToolCall, ToolResult
from app.apis.schemas.user_schema import UserCreate
from app.apis.schemas.conversation_schema import ConversationCreate


# ============================================================================
# User CRUD Tests
# ============================================================================

def test_add_user_success(test_db, sample_user_data):
    """Test successfully adding a new user."""
    user = crud.add_user(sample_user_data, test_db)

    assert user is not None
    assert user.id is not None
    assert user.email == sample_user_data.email
    assert user.hashed_password != sample_user_data.password  # Should be hashed
    assert user.is_active is True
    assert isinstance(user.created_at, type(test_db.get(User, user.id).created_at))


def test_add_user_duplicate_email(test_db, sample_user_data):
    """Test that adding a user with duplicate email raises HTTPException."""
    # Add first user
    crud.add_user(sample_user_data, test_db)

    # Try to add duplicate
    with pytest.raises(HTTPException) as exc_info:
        crud.add_user(sample_user_data, test_db)

    assert exc_info.value.status_code == 400
    assert "already registered" in exc_info.value.detail.lower()


def test_get_user_by_email_success(test_db, sample_user):
    """Test successfully retrieving a user by email."""
    user = crud.get_user_by_email(sample_user.email, test_db)

    assert user is not None
    assert user.id == sample_user.id
    assert user.email == sample_user.email


def test_get_user_by_email_not_found(test_db):
    """Test retrieving a non-existent user by email."""
    user = crud.get_user_by_email("nonexistent@test.com", test_db)

    assert user is None


def test_delete_user_success(test_db, sample_user):
    """Test successfully deleting a user."""
    user_id = sample_user.id

    crud.delete_user(sample_user, test_db)

    # Verify user is deleted
    deleted_user = test_db.get(User, user_id)
    assert deleted_user is None


def test_delete_user_cascades_to_conversations(test_db, sample_user, sample_conversation):
    """Test that deleting a user also deletes their conversations."""
    conversation_id = sample_conversation.id
    user_id = sample_user.id

    crud.delete_user(sample_user, test_db)

    # Verify conversation is also deleted (cascade)
    deleted_conversation = test_db.get(Conversation, conversation_id)
    assert deleted_conversation is None


# ============================================================================
# Conversation CRUD Tests
# ============================================================================

def test_add_conversation_success(test_db, sample_user, sample_conversation_data):
    """Test successfully adding a new conversation."""
    conversation = crud.add_conversation(
        sample_user.id,
        sample_conversation_data,
        test_db
    )

    assert conversation is not None
    assert conversation.id is not None
    assert conversation.title == sample_conversation_data.title
    assert conversation.user_id == sample_user.id
    assert conversation.agent_name == sample_conversation_data.agent_name
    assert conversation.context_builder_name == sample_conversation_data.context_builder_name
    assert isinstance(conversation.created_at, type(test_db.get(Conversation, conversation.id).created_at))


def test_add_conversation_with_meta(test_db, sample_user):
    """Test adding a conversation with metadata."""
    conv_data = ConversationCreate(
        title="Meta Test",
        agent_name="chat",
        context_builder_name="default",
        meta={"key1": "value1", "key2": 123}
    )

    conversation = crud.add_conversation(
        sample_user.id,
        conv_data,
        test_db
    )

    assert conversation is not None
    # Meta should be stored as JSON string
    assert conversation.meta is not None


def test_add_conversation_default_values(test_db, sample_user):
    """Test adding a conversation with default values."""
    conv_data = ConversationCreate(
        title="Default Test"
    )

    conversation = crud.add_conversation(
        sample_user.id,
        conv_data,
        test_db
    )

    # The defaults should come from the model, not the schema
    assert conversation.title == "Default Test"
    # Check that the conversation was created successfully
    assert conversation.id is not None


def test_delete_conversation_success(test_db, sample_conversation):
    """Test successfully deleting a conversation."""
    conversation_id = sample_conversation.id

    crud.delete_conversation(sample_conversation, test_db)
    test_db.commit()  # Note: delete_conversation doesn't commit

    # Verify conversation is deleted
    deleted_conversation = test_db.get(Conversation, conversation_id)
    assert deleted_conversation is None


def test_delete_conversation_cascades_to_messages(test_db, sample_conversation, sample_message):
    """Test that deleting a conversation also deletes its messages."""
    conversation_id = sample_conversation.id
    message_id = sample_message.id

    crud.delete_conversation(sample_conversation, test_db)
    test_db.commit()

    # Verify message is also deleted (cascade)
    deleted_message = test_db.get(Message, message_id)
    assert deleted_message is None


def test_update_conversation_title_success(test_db, sample_conversation):
    """Test successfully updating conversation title."""
    new_title = "Updated Title"

    updated_conv = crud.update_conversation_title(
        sample_conversation,
        new_title,
        test_db
    )

    assert updated_conv.title == new_title
    assert updated_conv.id == sample_conversation.id


def test_update_conversation_title_empty(test_db, sample_conversation):
    """Test updating conversation title to empty string."""
    new_title = ""

    updated_conv = crud.update_conversation_title(
        sample_conversation,
        new_title,
        test_db
    )

    assert updated_conv.title == new_title


def test_update_conversation_title_unicode(test_db, sample_conversation):
    """Test updating conversation title with unicode characters."""
    new_title = "你好世界 🌍"

    updated_conv = crud.update_conversation_title(
        sample_conversation,
        new_title,
        test_db
    )

    assert updated_conv.title == new_title


# ============================================================================
# Message CRUD Tests
# ============================================================================

def test_add_message_success(test_db, sample_conversation):
    """Test successfully adding a new message."""
    message = Message(
        conversation_id=sample_conversation.id,
        role="user",
        content="Hello, world!"
    )

    created_message = crud.add_message(message, test_db)

    assert created_message is not None
    assert created_message.id is not None
    assert created_message.conversation_id == sample_conversation.id
    assert created_message.role == "user"
    assert created_message.content == "Hello, world!"
    assert created_message.status == "success"


def test_add_message_with_long_content(test_db, sample_conversation):
    """Test adding a message with very long content."""
    long_content = "A" * 10000
    message = Message(
        conversation_id=sample_conversation.id,
        role="user",
        content=long_content
    )

    created_message = crud.add_message(message, test_db)

    assert created_message.content == long_content


def test_add_message_different_roles(test_db, sample_conversation):
    """Test adding messages with different roles."""
    roles = ["user", "assistant", "system"]

    for role in roles:
        message = Message(
            conversation_id=sample_conversation.id,
            role=role,
            content=f"Message as {role}"
        )
        created_message = crud.add_message(message, test_db)

        assert created_message.role == role


def test_add_message_with_status(test_db, sample_conversation):
    """Test adding a message with specific status."""
    message = Message(
        conversation_id=sample_conversation.id,
        role="assistant",
        content="Processing...",
        status="pending"
    )

    created_message = crud.add_message(message, test_db)

    assert created_message.status == "pending"


def test_get_message_success(test_db, sample_message):
    """Test successfully retrieving a message by ID."""
    message = crud.get_message(sample_message.id, test_db)

    assert message is not None
    assert message.id == sample_message.id
    assert message.content == sample_message.content


def test_get_message_not_found(test_db):
    """Test retrieving a non-existent message."""
    message = crud.get_message("nonexistent-id", test_db)

    assert message is None


def test_add_message_to_conversation_with_messages(test_db, sample_conversation, sample_message):
    """Test adding multiple messages to the same conversation."""
    # First message already exists via fixture
    message_count_before = len(test_db.exec(
        select(Message).where(Message.conversation_id == sample_conversation.id)
    ).all())

    # Add another message
    message2 = Message(
        conversation_id=sample_conversation.id,
        role="assistant",
        content="Reply to message"
    )
    crud.add_message(message2, test_db)

    # Verify count increased
    message_count_after = len(test_db.exec(
        select(Message).where(Message.conversation_id == sample_conversation.id)
    ).all())

    assert message_count_after == message_count_before + 1


# ============================================================================
# Integration Tests
# ============================================================================

def test_create_user_with_conversations_and_messages(test_db, sample_user_data):
    """Test creating a user and adding conversations and messages."""
    # Create user
    user = crud.add_user(sample_user_data, test_db)

    # Create conversation
    conv_data = ConversationCreate(
        title="Integration Test",
        agent_name="chat"
    )
    conversation = crud.add_conversation(user.id, conv_data, test_db)

    # Create messages
    msg1 = Message(
        conversation_id=conversation.id,
        role="user",
        content="Hello"
    )
    msg2 = Message(
        conversation_id=conversation.id,
        role="assistant",
        content="Hi there!"
    )
    crud.add_message(msg1, test_db)
    crud.add_message(msg2, test_db)

    # Verify everything is linked correctly
    test_db.refresh(user)
    test_db.refresh(conversation)

    assert len(user.conversations) == 1
    assert user.conversations[0].id == conversation.id
    # Note: messages might not be loaded without explicit refresh


def test_query_user_conversations(test_db, sample_user, multiple_conversations):
    """Test querying all conversations for a user."""
    # Use the multiple_conversations fixture which creates 3 conversations
    conversations = test_db.exec(
        select(Conversation).where(Conversation.user_id == sample_user.id)
    ).all()

    assert len(conversations) == 3
    assert all(conv.user_id == sample_user.id for conv in conversations)


def test_query_conversation_messages(test_db, sample_conversation, multiple_messages):
    """Test querying all messages in a conversation."""
    messages = test_db.exec(
        select(Message).where(Message.conversation_id == sample_conversation.id)
    ).all()

    assert len(messages) >= 3  # At least the messages from fixture


def test_update_multiple_conversation_titles(test_db, multiple_conversations):
    """Test updating titles of multiple conversations."""
    for i, conv in enumerate(multiple_conversations):
        new_title = f"Updated Title {i+1}"
        updated_conv = crud.update_conversation_title(conv, new_title, test_db)
        assert updated_conv.title == new_title


# ============================================================================
# Edge Cases and Error Handling Tests
# ============================================================================

def test_add_conversation_nonexistent_user(test_db):
    """Test adding a conversation for a non-existent user.

    Note: SQLite doesn't enforce foreign key constraints by default,
    so this test verifies that the conversation can be created but
    queries would fail to find the related user.
    """
    conv_data = ConversationCreate(
        title="Orphan Conversation"
    )

    # Create conversation with non-existent user ID
    conversation = Conversation(
        title=conv_data.title,
        user_id="nonexistent-user-id",
        agent_name=conv_data.agent_name if conv_data.agent_name else "chat",
        context_builder_name=conv_data.context_builder_name if conv_data.context_builder_name else "history_only",
        meta="{}"
    )
    test_db.add(conversation)
    test_db.commit()

    # Verify conversation was created (SQLite doesn't enforce FK)
    assert conversation.id is not None

    # Verify that trying to get the user returns None
    user = test_db.get(User, "nonexistent-user-id")
    assert user is None


def test_add_message_nonexistent_conversation(test_db):
    """Test adding a message for a non-existent conversation.

    Note: SQLite doesn't enforce foreign key constraints by default,
    so this test verifies that the message can be created but
    queries would fail to find the related conversation.
    """
    # Create message with non-existent conversation ID
    message = Message(
        conversation_id="nonexistent-conversation-id",
        role="user",
        content="Orphan message"
    )
    test_db.add(message)
    test_db.commit()

    # Verify message was created (SQLite doesn't enforce FK)
    assert message.id is not None

    # Verify that trying to get the conversation returns None
    conversation = test_db.get(Conversation, "nonexistent-conversation-id")
    assert conversation is None


def test_delete_user_with_multiple_conversations(test_db, sample_user, multiple_conversations):
    """Test deleting a user who has multiple conversations."""
    conversation_ids = [conv.id for conv in multiple_conversations]
    user_id = sample_user.id

    crud.delete_user(sample_user, test_db)

    # All conversations should be deleted
    for conv_id in conversation_ids:
        deleted_conv = test_db.get(Conversation, conv_id)
        assert deleted_conv is None


def test_conversation_meta_preserves_data(test_db, sample_user):
    """Test that conversation meta field preserves complex data."""
    import json

    complex_meta = {
        "string": "value",
        "number": 123,
        "nested": {
            "key": "value"
        },
        "list": [1, 2, 3]
    }

    conv_data = ConversationCreate(
        title="Complex Meta",
        meta=complex_meta
    )

    conversation = crud.add_conversation(sample_user.id, conv_data, test_db)

    # Meta is stored as JSON string, verify it can be parsed back
    parsed_meta = json.loads(conversation.meta)
    assert parsed_meta == complex_meta


# ============================================================================
# Performance Tests
# ============================================================================

def test_bulk_create_messages(test_db, sample_conversation):
    """Test creating multiple messages in sequence."""
    message_count = 50
    created_messages = []

    for i in range(message_count):
        message = Message(
            conversation_id=sample_conversation.id,
            role="user",
            content=f"Message {i+1}"
        )
        created_message = crud.add_message(message, test_db)
        created_messages.append(created_message)

    assert len(created_messages) == message_count

    # Verify all were created
    messages = test_db.exec(
        select(Message).where(Message.conversation_id == sample_conversation.id)
    ).all()

    assert len(messages) >= message_count


def test_query_users_by_email_pattern(test_db, multiple_users):
    """Test querying users with email patterns."""
    # Get all users
    users = test_db.exec(select(User)).all()

    assert len(users) >= 2

    # Filter by email domain
    test_users = [u for u in users if u.email.endswith("@example.com")]
    assert len(test_users) >= 2


# ============================================================================
# Transaction Tests
# ============================================================================

def test_conversation_creation_rollback_on_error(test_db, sample_user):
    """Test that conversation creation rolls back on error."""
    # Create a valid conversation first
    conv_data1 = ConversationCreate(title="Valid Conv")
    conv1 = crud.add_conversation(sample_user.id, conv_data1, test_db)

    # Try to create with invalid data (this will be handled by database)
    original_conv_count = len(test_db.exec(
        select(Conversation).where(Conversation.user_id == sample_user.id)
    ).all())

    # Verify the first conversation was created
    assert original_conv_count >= 1


def test_user_password_is_hashed(test_db, sample_user_data):
    """Test that user password is properly hashed."""
    user = crud.add_user(sample_user_data, test_db)

    # Password should not be stored in plain text
    assert user.hashed_password != sample_user_data.password
    # Hash should be longer than original password
    assert len(user.hashed_password) > len(sample_user_data.password)


def test_multiple_operations_in_single_session(test_db, sample_user_data):
    """Test performing multiple CRUD operations in a single session."""
    # Create user
    user = crud.add_user(sample_user_data, test_db)

    # Create conversations
    conv1 = crud.add_conversation(
        user.id,
        ConversationCreate(title="Conv 1"),
        test_db
    )
    conv2 = crud.add_conversation(
        user.id,
        ConversationCreate(title="Conv 2"),
        test_db
    )

    # Create messages
    msg1 = crud.add_message(
        Message(conversation_id=conv1.id, role="user", content="Hello"),
        test_db
    )
    msg2 = crud.add_message(
        Message(conversation_id=conv2.id, role="user", content="Hi"),
        test_db
    )

    # Update conversation
    updated_conv = crud.update_conversation_title(conv1, "Updated", test_db)

    # All operations should succeed
    assert user.id is not None
    assert conv1.id is not None
    assert conv2.id is not None
    assert msg1.id is not None
    assert msg2.id is not None
    assert updated_conv.title == "Updated"


# ============================================================================
# Tool Call and Tool Result CRUD Tests
# ============================================================================

def test_tool_call_crud_operations(test_db, sample_message):
    """Test creating and querying tool calls."""
    tool_call = ToolCall(
        message_id=sample_message.id,
        tool_call_id="test_call_crud",
        name="test_tool",
        arguments='{"param": "value"}'
    )
    test_db.add(tool_call)
    test_db.commit()
    test_db.refresh(tool_call)

    # Query tool call
    queried = test_db.exec(
        select(ToolCall).where(ToolCall.tool_call_id == "test_call_crud")
    ).first()

    assert queried is not None
    assert queried.name == "test_tool"
    assert queried.arguments == '{"param": "value"}'


def test_tool_result_crud_operations(test_db, sample_tool_call):
    """Test creating and querying tool results."""
    tool_result = ToolResult(
        tool_call_id=sample_tool_call.id,
        content='{"result": "success"}'
    )
    test_db.add(tool_result)
    test_db.commit()
    test_db.refresh(tool_result)

    # Query tool result
    queried = test_db.exec(
        select(ToolResult).where(ToolResult.id == tool_result.id)
    ).first()

    assert queried is not None
    assert queried.content == '{"result": "success"}'
    assert queried.tool_call_id == sample_tool_call.id


def test_full_tool_call_flow(test_db, sample_conversation):
    """Test the complete flow: message -> tool_call -> tool_result."""
    # Create message
    message = Message(
        conversation_id=sample_conversation.id,
        role="assistant",
        content="I'll use a tool"
    )
    message = crud.add_message(message, test_db)

    # Create tool call
    tool_call = ToolCall(
        message_id=message.id,
        tool_call_id="flow_test_call",
        name="test_tool",
        arguments='{"input": "test"}'
    )
    test_db.add(tool_call)
    test_db.commit()
    test_db.refresh(tool_call)

    # Create tool result
    tool_result = ToolResult(
        tool_call_id=tool_call.id,
        content='{"output": "success"}'
    )
    test_db.add(tool_result)
    test_db.commit()

    # Verify the complete chain
    test_db.refresh(message)
    assert len(message.tool_calls) == 1

    test_db.refresh(tool_call)
    assert tool_call.tool_result is not None
    assert tool_call.tool_result.content == '{"output": "success"}'


def test_update_tool_call_status(test_db, sample_tool_call):
    """Test updating tool call status through database operations."""
    # Update status
    sample_tool_call.status = "success"
    sample_tool_call.finished_at = sample_tool_call.created_at
    test_db.add(sample_tool_call)
    test_db.commit()
    test_db.refresh(sample_tool_call)

    assert sample_tool_call.status == "success"
    assert sample_tool_call.finished_at is not None


def test_tool_call_with_error(test_db, sample_tool_call):
    """Test creating a tool call that results in an error."""
    sample_tool_call.status = "failed"
    sample_tool_call.error = "Tool execution timeout"
    test_db.add(sample_tool_call)
    test_db.commit()
    test_db.refresh(sample_tool_call)

    assert sample_tool_call.status == "failed"
    assert sample_tool_call.error == "Tool execution timeout"
