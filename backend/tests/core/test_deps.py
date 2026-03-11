"""
Core Dependencies Unit Tests

核心依赖注入单元测试

Tests for FastAPI dependencies in app.core.deps module:
- get_current_user() - User authentication from JWT token
- get_current_conversation() - Conversation permission verification
- get_event_bus() - Event bus retrieval from DI container
"""

import pytest
from unittest.mock import Mock, MagicMock, patch
from fastapi import HTTPException, status
from sqlmodel import Session

from app.core.deps import (
    get_current_user,
    get_current_conversation,
    get_event_bus,
    CurrentUser,
    CurrentConversation,
    EventBusDep,
    reusable_oauth2,
    SessionDep,
    TokenDep,
)
from app.database.schema import User, Conversation
from app.application.interfaces.event_bus import IEventBus
from jose import JWTError, ExpiredSignatureError


class TestGetCurrentUser:
    """测试用户认证功能"""

    def test_get_current_user_success(self, db_session: Session):
        """测试成功获取已认证用户"""
        # 创建测试用户
        user = User(
            id="test-user-123",
            email="test@example.com",
            hashed_password="hashed_password",
            is_active=True,
        )
        db_session.add(user)
        db_session.commit()

        # Mock decode_token 返回用户ID
        with patch("app.core.deps.decode_token", return_value="test-user-123"):
            result = get_current_user(db_session, "valid_token")

        # 验证返回的用户对象
        assert result is not None
        assert result.id == "test-user-123"
        assert result.email == "test@example.com"
        assert result.is_active is True

    def test_get_current_user_with_jwt_error(self, db_session: Session):
        """测试 JWT token 无效时抛出 403 异常"""
        with patch("app.core.deps.decode_token", side_effect=JWTError("Invalid token")):
            with pytest.raises(HTTPException) as exc_info:
                get_current_user(db_session, "invalid_token")

        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
        assert exc_info.value.detail == "Could not validate credentials"

    def test_get_current_user_with_expired_token(self, db_session: Session):
        """测试 JWT token 过期时抛出 403 异常"""
        with patch(
            "app.core.deps.decode_token",
            side_effect=ExpiredSignatureError("Token expired")
        ):
            with pytest.raises(HTTPException) as exc_info:
                get_current_user(db_session, "expired_token")

        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
        assert exc_info.value.detail == "Could not validate credentials"

    def test_get_current_user_not_found(self, db_session: Session):
        """测试用户不存在时抛出 404 异常"""
        # Mock decode_token 返回不存在的用户ID
        with patch("app.core.deps.decode_token", return_value="nonexistent-user"):
            with pytest.raises(HTTPException) as exc_info:
                get_current_user(db_session, "valid_token")

        assert exc_info.value.status_code == 404
        assert exc_info.value.detail == "User not found"

    def test_get_current_user_inactive(self, db_session: Session):
        """测试未激活用户抛出 400 异常"""
        # 创建未激活用户
        user = User(
            id="inactive-user-123",
            email="inactive@example.com",
            hashed_password="hashed_password",
            is_active=False,
        )
        db_session.add(user)
        db_session.commit()

        # Mock decode_token 返回未激活用户ID
        with patch("app.core.deps.decode_token", return_value="inactive-user-123"):
            with pytest.raises(HTTPException) as exc_info:
                get_current_user(db_session, "valid_token")

        assert exc_info.value.status_code == 400
        assert exc_info.value.detail == "Inactive user"

    def test_get_current_user_preserves_user_attributes(self, db_session: Session):
        """测试返回的用户对象包含所有必要属性"""
        user = User(
            id="test-user-456",
            email="user456@example.com",
            hashed_password="hashed_password",
            is_active=True,
        )
        db_session.add(user)
        db_session.commit()

        with patch("app.core.deps.decode_token", return_value="test-user-456"):
            result = get_current_user(db_session, "valid_token")

        assert result.id == "test-user-456"
        assert result.email == "user456@example.com"
        assert result.hashed_password == "hashed_password"
        assert result.is_active is True
        assert hasattr(result, "created_at")


class TestGetCurrentConversation:
    """测试对话权限验证功能"""

    def test_get_current_conversation_success(self, db_session: Session):
        """测试成功获取用户自己的对话"""
        # 创建测试用户和对话
        user = User(
            id="user-conv-123",
            email="userconv@example.com",
            hashed_password="hashed_password",
            is_active=True,
        )
        db_session.add(user)
        db_session.flush()

        conversation = Conversation(
            id="conv-123",
            title="Test Conversation",
            agent_name="chat",
            context_builder_name="history_only",
            user_id="user-conv-123",
        )
        db_session.add(conversation)
        db_session.commit()

        result = get_current_conversation(db_session, user, "conv-123")

        assert result is not None
        assert result.id == "conv-123"
        assert result.title == "Test Conversation"
        assert result.user_id == "user-conv-123"

    def test_get_current_conversation_not_found(self, db_session: Session):
        """测试对话不存在时抛出 404 异常"""
        user = User(
            id="user-404",
            email="user404@example.com",
            hashed_password="hashed_password",
            is_active=True,
        )

        with pytest.raises(HTTPException) as exc_info:
            get_current_conversation(db_session, user, "nonexistent-conv")

        assert exc_info.value.status_code == 404
        assert exc_info.value.detail == "Conversation not found"

    def test_get_current_conversation_forbidden(self, db_session: Session):
        """测试访问其他用户的对话时抛出 403 异常"""
        # 创建用户 A
        user_a = User(
            id="user-a-123",
            email="usera@example.com",
            hashed_password="hashed_password",
            is_active=True,
        )
        db_session.add(user_a)

        # 创建用户 B
        user_b = User(
            id="user-b-456",
            email="userb@example.com",
            hashed_password="hashed_password",
            is_active=True,
        )
        db_session.add(user_b)
        db_session.flush()

        # 创建属于用户 A 的对话
        conversation = Conversation(
            id="conv-a-123",
            title="User A Conversation",
            agent_name="chat",
            context_builder_name="history_only",
            user_id="user-a-123",  # 属于用户 A
        )
        db_session.add(conversation)
        db_session.commit()

        # 用户 B 尝试访问用户 A 的对话
        with pytest.raises(HTTPException) as exc_info:
            get_current_conversation(db_session, user_b, "conv-a-123")

        assert exc_info.value.status_code == 403
        assert exc_info.value.detail == "Forbidden"

    def test_get_current_conversation_preserves_attributes(self, db_session: Session):
        """测试返回的对话对象包含所有必要属性"""
        user = User(
            id="user-attrs-123",
            email="userattrs@example.com",
            hashed_password="hashed_password",
            is_active=True,
        )
        db_session.add(user)
        db_session.flush()

        conversation = Conversation(
            id="conv-attrs-123",
            title="Attribute Test",
            agent_name="deep_research",
            context_builder_name="rag",
            meta='{"test": "value"}',
            user_id="user-attrs-123",
        )
        db_session.add(conversation)
        db_session.commit()

        result = get_current_conversation(db_session, user, "conv-attrs-123")

        assert result.id == "conv-attrs-123"
        assert result.title == "Attribute Test"
        assert result.agent_name == "deep_research"
        assert result.context_builder_name == "rag"
        assert result.meta == '{"test": "value"}'
        assert result.user_id == "user-attrs-123"
        assert hasattr(result, "created_at")
        assert hasattr(result, "updated_at")

    def test_get_current_conversation_multiple_conversations_same_user(
        self, db_session: Session
    ):
        """测试同一用户的多个对话都能正确访问"""
        user = User(
            id="user-multi-123",
            email="usermulti@example.com",
            hashed_password="hashed_password",
            is_active=True,
        )
        db_session.add(user)
        db_session.flush()

        # 创建多个对话
        conv1 = Conversation(
            id="conv-1",
            title="Conversation 1",
            agent_name="chat",
            context_builder_name="history_only",
            user_id="user-multi-123",
        )
        conv2 = Conversation(
            id="conv-2",
            title="Conversation 2",
            agent_name="deep_research",
            context_builder_name="rag",
            user_id="user-multi-123",
        )
        conv3 = Conversation(
            id="conv-3",
            title="Conversation 3",
            agent_name="chat",
            context_builder_name="history_only",
            user_id="user-multi-123",
        )
        db_session.add_all([conv1, conv2, conv3])
        db_session.commit()

        # 验证所有对话都能被正确访问
        result1 = get_current_conversation(db_session, user, "conv-1")
        result2 = get_current_conversation(db_session, user, "conv-2")
        result3 = get_current_conversation(db_session, user, "conv-3")

        assert result1.id == "conv-1"
        assert result2.id == "conv-2"
        assert result3.id == "conv-3"


class TestGetEventBus:
    """测试事件总线获取功能"""

    @patch("app.core.deps.container")
    def test_get_event_bus_success(self, mock_container):
        """测试成功从 DI 容器获取事件总线"""
        # 创建 mock 事件总线
        mock_event_bus = Mock(spec=IEventBus)
        mock_container.event_bus.return_value = mock_event_bus

        result = get_event_bus()

        assert result is not None
        assert result == mock_event_bus
        mock_container.event_bus.assert_called_once()

    @patch("app.core.deps.container")
    def test_get_event_bus_returns_implemented_interface(self, mock_container):
        """测试返回的事件总线实现了 IEventBus 接口"""
        mock_event_bus = MagicMock(spec=IEventBus)
        mock_container.event_bus.return_value = mock_event_bus

        result = get_event_bus()

        # 验证返回的对象实现了 IEventBus 接口的方法
        assert hasattr(result, "send")
        assert hasattr(result, "read")
        assert hasattr(result, "ack")
        assert hasattr(result, "create_consumer")
        assert hasattr(result, "clear_topic")
        assert hasattr(result, "close")

    @patch("app.core.deps.container")
    def test_get_event_bus_multiple_calls(self, mock_container):
        """测试多次调用 get_event_bus 返回相同实例（单例）"""
        mock_event_bus = Mock(spec=IEventBus)
        mock_container.event_bus.return_value = mock_event_bus

        result1 = get_event_bus()
        result2 = get_event_bus()
        result3 = get_event_bus()

        # 验证所有调用返回相同的实例
        assert result1 is result2
        assert result2 is result3
        assert mock_container.event_bus.call_count == 3


class TestDependencyAnnotations:
    """测试依赖注入类型注解"""

    def test_session_dep_is_annotation(self):
        """测试 SessionDep 是正确的类型注解"""
        # SessionDep 应该是一个 Annotated 类型
        assert hasattr(SessionDep, "__metadata__")
        assert hasattr(SessionDep, "__origin__")

    def test_token_dep_is_annotation(self):
        """测试 TokenDep 是正确的类型注解"""
        # TokenDep 应该是一个 Annotated 类型
        assert hasattr(TokenDep, "__metadata__")
        assert hasattr(TokenDep, "__origin__")

    def test_current_user_is_annotation(self):
        """测试 CurrentUser 是正确的类型注解"""
        # CurrentUser 应该是一个 Annotated 类型
        assert hasattr(CurrentUser, "__metadata__")
        assert hasattr(CurrentUser, "__origin__")

    def test_current_conversation_is_annotation(self):
        """测试 CurrentConversation 是正确的类型注解"""
        # CurrentConversation 应该是一个 Annotated 类型
        assert hasattr(CurrentConversation, "__metadata__")
        assert hasattr(CurrentConversation, "__origin__")

    def test_event_bus_dep_is_annotation(self):
        """测试 EventBusDep 是正确的类型注解"""
        # EventBusDep 应该是一个 Annotated 类型
        assert hasattr(EventBusDep, "__metadata__")
        assert hasattr(EventBusDep, "__origin__")

    def test_reusable_oauth2_instance(self):
        """测试 reusable_oauth2 是 OAuth2PasswordBearer 实例"""
        from fastapi.security import OAuth2PasswordBearer

        assert isinstance(reusable_oauth2, OAuth2PasswordBearer)
        # Verify the tokenUrl is correctly configured in the model
        assert hasattr(reusable_oauth2, "model")
        assert reusable_oauth2.model.flows.password is not None
        assert reusable_oauth2.model.flows.password.tokenUrl == "/api/v1/user/login/password"


class TestIntegrationScenarios:
    """集成测试场景"""

    def test_user_authentication_flow(self, db_session: Session):
        """测试完整的用户认证流程"""
        # 创建激活用户
        user = User(
            id="flow-user-123",
            email="flow@example.com",
            hashed_password="hashed_password",
            is_active=True,
        )
        db_session.add(user)
        db_session.commit()

        # 模拟完整的认证流程
        with patch("app.core.deps.decode_token", return_value="flow-user-123"):
            authenticated_user = get_current_user(db_session, "valid_token")

        assert authenticated_user.id == "flow-user-123"
        assert authenticated_user.is_active is True

    def test_user_conversation_access_flow(self, db_session: Session):
        """测试用户访问对话的完整流程"""
        # 创建用户和对话
        user = User(
            id="flow-user-456",
            email="flow456@example.com",
            hashed_password="hashed_password",
            is_active=True,
        )
        db_session.add(user)
        db_session.flush()

        conversation = Conversation(
            id="flow-conv-456",
            title="Flow Test Conversation",
            agent_name="chat",
            context_builder_name="history_only",
            user_id="flow-user-456",
        )
        db_session.add(conversation)
        db_session.commit()

        # 验证用户可以访问自己的对话
        result = get_current_conversation(db_session, user, "flow-conv-456")
        assert result.id == "flow-conv-456"
        assert result.user_id == "flow-user-456"

    def test_unauthorized_conversation_access_attempt(self, db_session: Session):
        """测试未授权对话访问被拒绝"""
        # 创建两个不同用户
        user1 = User(
            id="flow-user-789",
            email="flow789@example.com",
            hashed_password="hashed_password",
            is_active=True,
        )
        user2 = User(
            id="flow-user-999",
            email="flow999@example.com",
            hashed_password="hashed_password",
            is_active=True,
        )
        db_session.add_all([user1, user2])
        db_session.flush()

        # 创建属于 user1 的对话
        conversation = Conversation(
            id="flow-conv-789",
            title="Protected Conversation",
            agent_name="chat",
            context_builder_name="history_only",
            user_id="flow-user-789",
        )
        db_session.add(conversation)
        db_session.commit()

        # user2 尝试访问 user1 的对话应该失败
        with pytest.raises(HTTPException) as exc_info:
            get_current_conversation(db_session, user2, "flow-conv-789")

        assert exc_info.value.status_code == 403
        assert exc_info.value.detail == "Forbidden"


class TestEdgeCases:
    """边界情况测试"""

    def test_get_current_user_with_empty_token(self, db_session: Session):
        """测试空 token 的情况"""
        with patch("app.core.deps.decode_token", side_effect=JWTError("Invalid token")):
            with pytest.raises(HTTPException) as exc_info:
                get_current_user(db_session, "")

        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN

    def test_get_current_conversation_with_empty_id(self, db_session: Session):
        """测试空对话 ID 的情况"""
        user = User(
            id="edge-user-123",
            email="edge@example.com",
            hashed_password="hashed_password",
            is_active=True,
        )

        with pytest.raises(HTTPException) as exc_info:
            get_current_conversation(db_session, user, "")

        assert exc_info.value.status_code == 404

    def test_get_current_user_case_sensitivity(self, db_session: Session):
        """测试用户 ID 大小写敏感性"""
        user = User(
            id="CaseSensitive-123",
            email="case@example.com",
            hashed_password="hashed_password",
            is_active=True,
        )
        db_session.add(user)
        db_session.commit()

        # 使用不同的 ID 应该找不到用户
        with patch("app.core.deps.decode_token", return_value="casesensitive-123"):
            with pytest.raises(HTTPException) as exc_info:
                get_current_user(db_session, "valid_token")

        assert exc_info.value.status_code == 404

    def test_conversation_id_case_sensitivity(self, db_session: Session):
        """测试对话 ID 大小写敏感性"""
        user = User(
            id="case-user-123",
            email="caseuser@example.com",
            hashed_password="hashed_password",
            is_active=True,
        )
        db_session.add(user)
        db_session.flush()

        conversation = Conversation(
            id="CaseSensitive-Conv-123",
            title="Case Test",
            agent_name="chat",
            context_builder_name="history_only",
            user_id="case-user-123",
        )
        db_session.add(conversation)
        db_session.commit()

        # 使用不同的 ID 应该找不到对话
        with pytest.raises(HTTPException) as exc_info:
            get_current_conversation(db_session, user, "casesensitive-conv-123")

        assert exc_info.value.status_code == 404
