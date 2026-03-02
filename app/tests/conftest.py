# app/tests/conftest.py
import pytest
from starlette.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from datetime import datetime, timedelta
from uuid import uuid4
import os

# Set test environment BEFORE importing app modules
os.environ["ENV"] = "testing"
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["GOOGLE_CLIENT_ID"] = "test_client_id"
os.environ["GOOGLE_CLIENT_SECRET"] = "test_client_secret"
os.environ["GOOGLE_REDIRECT_URI"] = "http://localhost:8000/auth/google/callback"

from app.core.database import Base, get_db
from app.main import app
from app.modules.users.model import User
from app.modules.roles.model import Role
from app.modules.roles.schema import RoleName
from app.modules.categories.model import Category
from app.modules.locations.model import Location
from app.modules.job_postings.model import JobPosting
from app.modules.permissions.model import Permission, PermissionKey, RolePermission
from app.modules.modules.model import Module


# Create in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    """Create a fresh database session for each test."""
    # Create all tables
    Base.metadata.create_all(bind=engine)

    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        # Drop all tables after test
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    """Create a test client with database dependency override."""

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
def test_role(db_session):
    """Create a test role."""
    role = Role(
        role_id=uuid4(),
        role_name=RoleName.CANDIDATE,
        description="Test user role",
    )
    db_session.add(role)
    db_session.commit()
    db_session.refresh(role)
    return role


@pytest.fixture(scope="function")
def test_admin_role(db_session):
    """Create a test admin role."""
    role = Role(
        role_id=uuid4(),
        role_name=RoleName.SYSTEM_ADMINISTRATOR,
        description="Test admin role",
    )
    db_session.add(role)
    db_session.commit()
    db_session.refresh(role)
    return role


@pytest.fixture(scope="function")
def test_user(db_session, test_role):
    """Create a test user."""
    user = User(
        user_id=uuid4(),
        email="test@example.com",
        password_hash="hashed_password",
        first_name="Test",
        last_name="User",
        role_id=test_role.role_id,
        is_external_consultant=False,
        mfa_enabled=False,
        is_active=True,
        is_deleted=False,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture(scope="function")
def test_google_user(db_session, test_role):
    """Create a test user with Google authentication."""
    user = User(
        user_id=uuid4(),
        email="google@example.com",
        password_hash=None,
        external_id="google_12345",
        first_name="Google",
        last_name="User",
        role_id=test_role.role_id,
        is_external_consultant=False,
        mfa_enabled=False,
        is_active=True,
        is_deleted=False,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def auth_token(test_user):
    """Generate a valid authentication token for test user."""
    from app.core.security import create_access_token

    token_data = {
        "sub": str(test_user.user_id),
        "email": test_user.email,
        "exp": datetime.utcnow() + timedelta(hours=1),
    }
    return create_access_token(token_data)


@pytest.fixture
def auth_headers(auth_token):
    """Generate authentication headers dict for test client."""
    return {"Authorization": f"Bearer {auth_token}"}


@pytest.fixture
def sample_user_data():
    """Sample data for creating a user."""
    return {
        "email": "newuser@example.com",
        "password": "securepassword123",
        "first_name": "New",
        "last_name": "User",
    }


@pytest.fixture
def sample_role_data():
    """Sample data for creating a role."""
    return {
        "role_name": "recruiter",
        "description": "Recruiter role for testing",
    }


@pytest.fixture
def sample_login_data(test_user):
    """Sample login request data."""
    return {
        "email": test_user.email,
        "password": "hashed_password",
    }
