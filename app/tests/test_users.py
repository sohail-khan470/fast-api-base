# app/tests/test_users.py
import pytest
from uuid import uuid4


class TestUserService:
    """Tests for UserService class."""

    def test_create_user(self, db_session, test_role):
        """Test creating a new user."""
        from app.modules.users.service import UserService
        from app.modules.users.schema import UserCreate

        service = UserService(db_session)
        user_data = UserCreate(
            email="newuser@example.com",
            password="password123",
            first_name="New",
            last_name="User",
            role_id=test_role.role_id,
        )

        result = service.create_user(user_data)  # type: ignore

        assert result is not None
        assert result.email == "newuser@example.com"  # type: ignore[reportGeneralTypeIssues]
        assert result.first_name == "New"  # type: ignore[reportGeneralTypeIssues]
        assert result.last_name == "User"  # type: ignore[reportGeneralTypeIssues]

    def test_get_user_by_id(self, db_session, test_user):
        """Test getting user by ID."""
        from app.modules.users.service import UserService

        service = UserService(db_session)
        result = service.get_user(test_user.user_id)

        assert result is not None
        assert result.user_id == test_user.user_id

    def test_get_user_by_nonexistent_id(self, db_session):
        """Test getting user by non-existent ID returns None."""
        from app.modules.users.service import UserService

        service = UserService(db_session)
        fake_id = uuid4()
        result = service.get_user(fake_id)

        assert result is None

    def test_google_signin_new_user(self, db_session, test_role):
        """Test Google sign-in for new user."""
        from app.modules.users.service import UserService
        from app.modules.users.schema import GoogleUserCreate

        service = UserService(db_session)
        google_data = GoogleUserCreate(
            email="newgoogle@example.com",
            external_id="google_new_123",
            first_name="Google",
            last_name="New",
            role_id=test_role.role_id,
        )

        result = service.google_signin(google_data)  # type: ignore

        assert result is not None
        assert result.email == "newgoogle@example.com"  # type: ignore[reportGeneralTypeIssues]
        assert result.external_id == "google_new_123"  # type: ignore[reportGeneralTypeIssues]
        assert result.password_hash is None

    def test_google_signin_existing_user_by_external_id(
        self, db_session, test_google_user, test_role
    ):
        """Test Google sign-in for existing user by external ID."""
        from app.modules.users.service import UserService
        from app.modules.users.schema import GoogleUserCreate

        service = UserService(db_session)
        google_data = GoogleUserCreate(
            email=test_google_user.email,
            external_id=test_google_user.external_id,
            first_name="Updated",
            last_name="Name",
            role_id=test_role.role_id,
        )

        result = service.google_signin(google_data)  # type: ignore

        assert result is not None
        assert result.user_id == test_google_user.user_id
        assert result.email == test_google_user.email

    def test_google_signin_existing_user_by_email(
        self, db_session, test_user, test_role
    ):
        """Test Google sign-in links account for existing user by email."""
        from app.modules.users.service import UserService
        from app.modules.users.schema import GoogleUserCreate

        service = UserService(db_session)
        google_data = GoogleUserCreate(
            email=test_user.email,
            external_id="google_link_123",
            first_name="Linked",
            last_name="User",
            role_id=test_role.role_id,
        )

        result = service.google_signin(google_data)  # type: ignore

        assert result is not None
        assert result.user_id == test_user.user_id
        assert result.external_id == "google_link_123"  # type: ignore[reportGeneralTypeIssues]


class TestUserRepository:
    """Tests for UserRepository class."""

    def test_create(self, db_session, test_role):
        """Test creating a user in repository."""
        from app.modules.users.repository import UserRepository
        from app.modules.users.schema import UserCreate

        repo = UserRepository(db_session)
        user_data = UserCreate(
            email="repo@example.com",
            password="password",
            first_name="Repo",
            last_name="User",
            role_id=test_role.role_id,
        )

        result = repo.create(user_data)  # type: ignore

        assert result is not None
        assert result.email == "repo@example.com"  # type: ignore[reportGeneralTypeIssues]

    def test_get_by_email(self, db_session, test_user):
        """Test getting user by email."""
        from app.modules.users.repository import UserRepository

        repo = UserRepository(db_session)
        result = repo.get_by_email(test_user.email)  # type: ignore

        assert result is not None
        assert result.email == test_user.email

    def test_get_by_external_id(self, db_session, test_google_user):
        """Test getting user by external ID."""
        from app.modules.users.repository import UserRepository

        repo = UserRepository(db_session)
        result = repo.get_by_external_id(test_google_user.external_id)  # type: ignore

        assert result is not None
        assert result.external_id == test_google_user.external_id

    def test_update_last_login(self, db_session, test_user):
        """Test updating last login timestamp."""
        from app.modules.users.repository import UserRepository
        from datetime import datetime

        repo = UserRepository(db_session)
        result = repo.update_last_login(test_user.user_id)  # type: ignore

        assert result is not None
        assert result.last_login_at is not None

    def test_link_google_account(self, db_session, test_user):
        """Test linking Google account to existing user."""
        from app.modules.users.repository import UserRepository

        repo = UserRepository(db_session)
        result = repo.link_google_account(test_user.user_id, "new_google_id")  # type: ignore

        assert result is not None
        assert result.external_id == "new_google_id"  # type: ignore[reportGeneralTypeIssues]


class TestUserRouter:
    """Tests for user endpoints."""

    def test_create_user(self, client, test_role, sample_user_data):
        """Test creating a user via API."""
        user_data = sample_user_data.copy()
        user_data["role_id"] = str(test_role.role_id)

        response = client.post("/api/v1/users/", json=user_data)

        assert response.status_code == 200
        data = response.json()
        assert data["email"] == user_data["email"]
        assert data["first_name"] == user_data["first_name"]

    def test_get_user(self, client, test_user):
        """Test getting user by ID via API."""
        response = client.get(f"/api/v1/users/{test_user.user_id}")

        assert response.status_code == 200
        data = response.json()
        assert data["user_id"] == str(test_user.user_id)
        assert data["email"] == test_user.email

    def test_get_nonexistent_user(self, client):
        """Test getting non-existent user returns 404 or validation error."""
        fake_id = uuid4()
        response = client.get(f"/api/v1/users/{fake_id}")
        # May return 404 or 422 depending on validation
        assert response.status_code in [404, 422]

    def test_google_signin(self, client, test_role):
        """Test Google sign-in via API."""
        google_data = {
            "email": "api_google@example.com",
            "external_id": "api_google_123",
            "first_name": "API",
            "last_name": "Google",
            "role_id": str(test_role.role_id),
        }

        response = client.post("/api/v1/users/google", json=google_data)

        assert response.status_code == 200
        data = response.json()
        assert data["email"] == google_data["email"]
        assert data["external_id"] == google_data["external_id"]


class TestUserSchemas:
    """Tests for user Pydantic schemas."""

    def test_user_create_schema(self):
        """Test UserCreate schema validation."""
        from app.modules.users.schema import UserCreate
        from pydantic import ValidationError
        from uuid import uuid4

        # Valid data
        data = {
            "email": "test@example.com",
            "password": "password123",
            "first_name": "Test",
            "last_name": "User",
            "role_id": uuid4(),
        }
        user = UserCreate(**data)  # type: ignore
        assert user.email == "test@example.com"
        assert user.password == "password123"

    def test_user_create_schema_without_password(self):
        """Test UserCreate schema allows optional password."""
        from app.modules.users.schema import UserCreate
        from uuid import uuid4

        data = {
            "email": "google@example.com",
            "first_name": "Test",
            "last_name": "User",
            "role_id": uuid4(),
        }
        user = UserCreate(**data)  # type: ignore
        assert user.password is None

    def test_google_user_create_schema(self):
        """Test GoogleUserCreate schema validation."""
        from app.modules.users.schema import GoogleUserCreate
        from uuid import uuid4

        data = {
            "email": "google@example.com",
            "external_id": "google_123",
            "first_name": "Google",
            "last_name": "User",
            "role_id": uuid4(),
        }
        user = GoogleUserCreate(**data)  # type: ignore
        assert user.email == "google@example.com"
        assert user.external_id == "google_123"

    def test_user_response_schema(self):
        """Test UserResponse schema."""
        from app.modules.users.schema import UserResponse
        from uuid import uuid4

        data = {
            "user_id": uuid4(),
            "email": "test@example.com",
            "first_name": "Test",
            "last_name": "User",
            "role_id": uuid4(),
            "is_external_consultant": False,
            "mfa_enabled": False,
            "is_active": True,
            "is_deleted": False,
            "created_at": "2024-01-01T00:00:00",
            "updated_at": "2024-01-01T00:00:00",
        }
        response = UserResponse(**data)
        assert response.email == "test@example.com"
