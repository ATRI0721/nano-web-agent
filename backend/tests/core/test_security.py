"""
Comprehensive unit tests for app.core.security module.

Tests cover:
- JWT token creation (create_access_token)
- JWT token decoding (decode_token)
- Password hashing (get_password_hash)
- Password verification (verify_password)
- Token expiration handling
- Exception handling (invalid tokens, expired tokens, etc.)
"""

import time
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

import pytest
from jose import jwt
from jose.exceptions import ExpiredSignatureError, JWTError

from app.core.config import config
from app.core.security import (
    create_access_token,
    decode_token,
    get_password_hash,
    verify_password,
    ALGORITHM,
)


class TestCreateAccessToken:
    """Test JWT token creation."""

    def test_create_access_token_returns_string(self):
        """Test that create_access_token returns a string."""
        token = create_access_token("user123")
        assert isinstance(token, str)

    def test_create_access_token_valid_jwt(self):
        """Test that create_access_token creates a valid JWT."""
        token = create_access_token("user123")
        # Should be decodable
        payload = jwt.decode(token, config.SECRET_KEY, algorithms=[ALGORITHM])
        assert payload["sub"] == "user123"

    def test_create_access_token_has_expiration(self):
        """Test that create_access_token sets expiration."""
        token = create_access_token("user123")
        payload = jwt.decode(token, config.SECRET_KEY, algorithms=[ALGORITHM])
        assert "exp" in payload

    def test_create_access_token_expiration_time(self):
        """Test that expiration is set correctly (default 3 days)."""
        token = create_access_token("user123")
        payload = jwt.decode(token, config.SECRET_KEY, algorithms=[ALGORITHM])

        # Calculate expected expiration
        expected_exp = datetime.now(timezone.utc) + timedelta(minutes=config.ACCESS_TOKEN_EXPIRE_MINUTES)
        actual_exp = datetime.fromtimestamp(payload["exp"], timezone.utc)

        # Allow 1 second tolerance
        assert abs((expected_exp - actual_exp).total_seconds()) < 1

    def test_create_access_token_with_different_subjects(self):
        """Test creating tokens with different subjects."""
        user1_token = create_access_token("user1")
        user2_token = create_access_token("user2")

        payload1 = jwt.decode(user1_token, config.SECRET_KEY, algorithms=[ALGORITHM])
        payload2 = jwt.decode(user2_token, config.SECRET_KEY, algorithms=[ALGORITHM])

        assert payload1["sub"] == "user1"
        assert payload2["sub"] == "user2"
        assert user1_token != user2_token

    def test_create_access_token_uniqueness(self):
        """Test that tokens are unique (different timestamps)."""
        token1 = create_access_token("user123")
        time.sleep(0.01)  # Small delay
        token2 = create_access_token("user123")

        # Tokens should be different due to different iat/exp
        assert token1 != token2


class TestDecodeToken:
    """Test JWT token decoding."""

    def test_decode_token_success(self):
        """Test successful token decoding."""
        token = create_access_token("user123")
        subject = decode_token(token)
        assert subject == "user123"

    def test_decode_token_returns_subject(self):
        """Test that decode_token returns the subject."""
        token = create_access_token("test-user-id")
        subject = decode_token(token)
        assert subject == "test-user-id"

    def test_decode_token_invalid_format(self):
        """Test decoding an invalid token format."""
        invalid_token = "not.a.valid.token"
        with pytest.raises(JWTError):
            decode_token(invalid_token)

    def test_decode_token_empty_string(self):
        """Test decoding an empty string."""
        with pytest.raises(JWTError):
            decode_token("")

    def test_decode_token_wrong_secret(self):
        """Test decoding with wrong secret."""
        token = create_access_token("user123")
        with patch("app.core.security.config.SECRET_KEY", "wrong-secret"):
            with pytest.raises(JWTError):
                decode_token(token)

    def test_decode_token_expired(self):
        """Test decoding an expired token."""
        # Create an expired token by mocking expiration
        with patch("app.core.security.config.ACCESS_TOKEN_EXPIRE_MINUTES", -1):
            # This should create an already expired token
            with patch("app.core.security.timedelta") as mock_timedelta:
                mock_timedelta.minutes = timedelta(minutes=-1)
                mock_timedelta.return_value = timedelta(minutes=-1)

                # Create token directly with past expiration
                from app.core.security import __create_access_token
                expired_token = __create_access_token("user123", timedelta(minutes=-1))

        with pytest.raises(ExpiredSignatureError):
            decode_token(expired_token)

    def test_decode_token_malformed_payload(self):
        """Test decoding a token with malformed payload."""
        # Create a token with invalid payload structure
        malformed_token = jwt.encode(
            {"invalid": "payload"},
            config.SECRET_KEY,
            algorithm=ALGORITHM
        )
        with pytest.raises(KeyError):
            decode_token(malformed_token)


class TestPasswordHashing:
    """Test password hashing functionality."""

    def test_get_password_hash_returns_string(self):
        """Test that get_password_hash returns a string."""
        hashed = get_password_hash("password123")
        assert isinstance(hashed, str)

    def test_get_password_hash_not_equal_to_plain(self):
        """Test that hashed password is not equal to plain password."""
        plain = "password123"
        hashed = get_password_hash(plain)
        assert hashed != plain

    def test_get_password_hash_contains_bcrypt_prefix(self):
        """Test that bcrypt hash has correct prefix."""
        hashed = get_password_hash("password123")
        # Bcrypt hashes typically start with $2b$, $2a$, or $2y$
        assert hashed.startswith("$2")

    def test_get_password_hash_uniqueness(self):
        """Test that hashing same password twice gives different hashes (salt)."""
        password = "password123"
        hash1 = get_password_hash(password)
        hash2 = get_password_hash(password)
        assert hash1 != hash2

    def test_get_password_hash_different_passwords(self):
        """Test that different passwords produce different hashes."""
        hash1 = get_password_hash("password1")
        hash2 = get_password_hash("password2")
        assert hash1 != hash2


class TestPasswordVerification:
    """Test password verification functionality."""

    def test_verify_password_correct(self):
        """Test verifying correct password."""
        plain = "password123"
        hashed = get_password_hash(plain)
        assert verify_password(plain, hashed) is True

    def test_verify_password_incorrect(self):
        """Test verifying incorrect password."""
        hashed = get_password_hash("password123")
        assert verify_password("wrongpassword", hashed) is False

    def test_verify_password_empty_string(self):
        """Test verifying empty string."""
        hashed = get_password_hash("password123")
        assert verify_password("", hashed) is False

    def test_verify_password_case_sensitive(self):
        """Test that password verification is case-sensitive."""
        hashed = get_password_hash("Password123")
        assert verify_password("password123", hashed) is False
        assert verify_password("Password123", hashed) is True

    def test_verify_password_with_special_characters(self):
        """Test password with special characters."""
        password = "P@ssw0rd!#$%"
        hashed = get_password_hash(password)
        assert verify_password(password, hashed) is True

    def test_verify_password_with_unicode(self):
        """Test password with unicode characters."""
        password = "密码123"
        hashed = get_password_hash(password)
        assert verify_password(password, hashed) is True

    def test_verify_password_invalid_hash(self):
        """Test verification with invalid hash format."""
        assert verify_password("password123", "invalid-hash") is False


class TestTokenExpiration:
    """Test token expiration edge cases."""

    def test_token_expiration_future(self):
        """Test that future token is valid."""
        token = create_access_token("user123")
        # Should not raise exception
        subject = decode_token(token)
        assert subject == "user123"

    def test_token_expiration_check(self):
        """Test checking expiration from payload."""
        token = create_access_token("user123")
        payload = jwt.decode(token, config.SECRET_KEY, algorithms=[ALGORITHM])

        exp_timestamp = payload["exp"]
        exp_datetime = datetime.fromtimestamp(exp_timestamp, timezone.utc)

        # Should be in the future
        assert exp_datetime > datetime.now(timezone.utc)

        # Should be approximately 3 days from now
        expected_exp = datetime.now(timezone.utc) + timedelta(minutes=config.ACCESS_TOKEN_EXPIRE_MINUTES)
        time_diff = abs((exp_datetime - expected_exp).total_seconds())
        assert time_diff < 1  # Within 1 second


class TestSecurityEdgeCases:
    """Test edge cases and boundary conditions."""

    def test_empty_subject(self):
        """Test creating token with empty subject."""
        token = create_access_token("")
        subject = decode_token(token)
        assert subject == ""

    def test_very_long_subject(self):
        """Test creating token with very long subject."""
        long_subject = "x" * 1000
        token = create_access_token(long_subject)
        subject = decode_token(token)
        assert subject == long_subject

    def test_subject_with_special_characters(self):
        """Test creating token with special characters in subject."""
        special_subject = "user@example.com"
        token = create_access_token(special_subject)
        subject = decode_token(token)
        assert subject == special_subject

    def test_unicode_subject(self):
        """Test creating token with unicode subject."""
        unicode_subject = "用户123"
        token = create_access_token(unicode_subject)
        subject = decode_token(token)
        assert subject == unicode_subject

    def test_very_long_password(self):
        """Test hashing very long password."""
        long_password = "a" * 1000
        hashed = get_password_hash(long_password)
        assert verify_password(long_password, hashed) is True

    def test_very_short_password(self):
        """Test hashing very short password."""
        short_password = "a"
        hashed = get_password_hash(short_password)
        assert verify_password(short_password, hashed) is True


class TestSecurityIntegration:
    """Integration tests for security module."""

    def test_full_authentication_flow(self):
        """Test complete authentication flow: hash -> verify -> create token -> decode."""
        # 1. Hash password
        password = "secure_password123"
        hashed = get_password_hash(password)

        # 2. Verify password
        assert verify_password(password, hashed) is True

        # 3. Create token
        token = create_access_token("user123")

        # 4. Decode token
        subject = decode_token(token)
        assert subject == "user123"

    def test_multiple_users_different_tokens(self):
        """Test that different users get different tokens."""
        token1 = create_access_token("user1")
        token2 = create_access_token("user2")
        token3 = create_access_token("user1")  # Same user again

        # Different users should have different tokens
        assert token1 != token2

        # Same user at different times should have different tokens
        assert token1 != token3

    def test_password_verification_consistency(self):
        """Test that password verification is consistent across multiple calls."""
        password = "test_password"
        hashed = get_password_hash(password)

        # Multiple verifications should all succeed
        assert verify_password(password, hashed) is True
        assert verify_password(password, hashed) is True
        assert verify_password(password, hashed) is True


# Pytest fixtures
@pytest.fixture
def sample_password():
    """Fixture providing a sample password."""
    return "test_password_123"


@pytest.fixture
def sample_hashed_password(sample_password):
    """Fixture providing a hashed sample password."""
    return get_password_hash(sample_password)


@pytest.fixture
def sample_token():
    """Fixture providing a sample JWT token."""
    return create_access_token("test_user_123")
