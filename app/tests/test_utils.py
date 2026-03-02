# app/tests/test_utils.py
import pytest
import hashlib
import secrets
from datetime import datetime
from uuid import UUID
from app.core.security import hash_password, verify_password


class TestPasswordHashing:
    """Tests for password hashing utilities."""

    def test_hash_password(self):
        """Test password hashing generates a hash."""

        password = "test_password_123"
        hashed = hash_password(password)

        assert hashed is not None
        assert hashed != password
        assert len(hashed) > len(password)

    def test_verify_password_correct(self):
        """Test password verification with correct password."""

        password = "correct_password"
        hashed = hash_password(password)

        assert verify_password(password, hashed) is True

    def test_verify_password_incorrect(self):
        """Test password verification with incorrect password."""

        password = "correct_password"
        wrong_password = "wrong_password"
        hashed = hash_password(password)

        assert verify_password(wrong_password, hashed) is False

    def test_hash_password_unique_salts(self):
        """Test that same password generates different hashes (due to salt)."""

        password = "same_password"
        hash1 = hash_password(password)
        hash2 = hash_password(password)

        assert hash1 != hash2


class TestHelpers:
    """Tests for helper utilities."""

    def test_validate_email_valid(self):
        """Test email validation with valid email."""
        from app.utils.helpers import validate_email

        valid_emails = [
            "test@example.com",
            "user.name@domain.org",
            "user+tag@example.co.uk",
        ]

        for email in valid_emails:
            assert validate_email(email) is True

    def test_validate_email_invalid(self):
        """Test email validation with invalid email."""
        from app.utils.helpers import validate_email

        invalid_emails = [
            "not-an-email",
            "@nodomain.com",
            "noat-sign.com",
            "spaces in@email.com",
        ]

        for email in invalid_emails:
            assert validate_email(email) is False

    def test_generate_uuid(self):
        """Test UUID generation."""
        from app.utils.helpers import generate_uuid

        uuid1 = generate_uuid()
        uuid2 = generate_uuid()

        assert uuid1 != uuid2
        assert len(str(uuid1)) == 36

    def test_format_date(self):
        """Test date formatting."""
        from app.utils.helpers import format_date

        date = datetime(2024, 1, 15, 10, 30, 0)
        formatted = format_date(date)

        assert "2024" in formatted
        assert "01" in formatted
        assert "15" in formatted

    def test_truncate_text(self):
        """Test text truncation."""
        from app.utils.helpers import truncate_text

        long_text = "This is a very long text that should be truncated."
        truncated = truncate_text(long_text, max_length=20)

        assert len(truncated) <= 23  # 20 chars + "..."
        assert truncated.endswith("...")

    def test_truncate_text_short(self):
        """Test text truncation with short text."""
        from app.utils.helpers import truncate_text

        short_text = "Short"
        truncated = truncate_text(short_text, max_length=20)

        assert truncated == short_text

    def test_slugify(self):
        """Test string slugification."""
        from app.utils.helpers import slugify

        text = "Hello World! How Are You?"
        slug = slugify(text)

        assert slug == "hello-world-how-are-you"
        assert " " not in slug
        assert "!" not in slug

    def test_random_string(self):
        """Test random string generation."""
        from app.utils.helpers import random_string

        str1 = random_string(length=10)
        str2 = random_string(length=10)

        assert len(str1) == 10
        assert len(str2) == 10
        assert str1 != str2


class TestSecurityHelpers:
    """Tests for security-related helpers."""

    def test_generate_secure_token(self):
        """Test secure token generation."""
        from app.utils.helpers import generate_secure_token

        token1 = generate_secure_token(16)  # 16 bytes = 32 hex chars
        token2 = generate_secure_token(16)

        assert len(token1) == 32
        assert token1 != token2

    def test_mask_sensitive_data(self):
        """Test masking of sensitive data."""
        from app.utils.helpers import mask_sensitive_data

        data = {"password": "secret123", "email": "test@example.com"}
        masked = mask_sensitive_data(data)

        assert masked["password"] == "******"
        assert masked["email"] == "test@example.com"  # Email not masked

    def test_mask_sensitive_data_credit_card(self):
        """Test masking credit card numbers."""
        from app.utils.helpers import mask_sensitive_data

        data = {"credit_card": "4111111111111111"}
        masked = mask_sensitive_data(
            data, sensitive_fields=["password", "secret", "token", "key", "credit_card"]
        )

        assert masked["credit_card"] == "******"


class TestValidationHelpers:
    """Tests for validation helpers."""

    def test_password_strength_weak(self):
        """Test password strength detection for weak passwords."""
        from app.utils.helpers import check_password_strength

        weak_passwords = ["123", "abc", "password"]

        for password in weak_passwords:
            result = check_password_strength(password)
            assert result["strength"] in ["weak", "medium"]

    def test_password_strength_strong(self):
        """Test password strength detection for strong passwords."""
        from app.utils.helpers import check_password_strength

        strong_password = "MyStr0ng!@#Password123"
        result = check_password_strength(strong_password)

        assert result["strength"] == "strong"

    def test_validate_uuid(self):
        """Test UUID validation."""
        from app.utils.helpers import is_valid_uuid
        from uuid import uuid4

        valid_uuid = str(uuid4())
        invalid_uuids = [
            "not-a-uuid",
            "12345",
            "550e8400-e29b-41d4-a716-446655440000x",  # Invalid character
        ]

        assert is_valid_uuid(valid_uuid) is True

        for invalid in invalid_uuids:
            assert is_valid_uuid(invalid) is False
