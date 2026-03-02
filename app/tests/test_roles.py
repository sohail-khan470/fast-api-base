# app/tests/test_roles.py
import pytest
from uuid import uuid4


class TestRoleService:
    """Tests for RoleService class."""

    def test_create_role(self, db_session):
        """Test creating a new role."""
        from app.modules.roles.service import RoleService
        from app.modules.roles.schema import RoleCreate
        from app.modules.roles.schema import RoleName

        service = RoleService(db_session)
        role_data = RoleCreate(
            role_name=RoleName.RECRUITER,
            description="Recruiter role for testing",
        )

        result = service.create_role(role_data)

        assert result is not None
        assert result.role_name == "recruiter"
        assert result.description == "Recruiter role for testing"

    def test_get_role_by_id(self, db_session, test_role):
        """Test getting role by ID."""
        from app.modules.roles.service import RoleService

        service = RoleService(db_session)
        result = service.get_role(test_role.role_id)

        assert result is not None
        assert result.role_id == test_role.role_id

    def test_get_role_by_nonexistent_id(self, db_session):
        """Test getting role by non-existent ID returns None."""
        from app.modules.roles.service import RoleService

        service = RoleService(db_session)
        fake_id = uuid4()
        result = service.get_role(fake_id)

        assert result is None

    def test_get_role_by_name(self, db_session, test_role):
        """Test getting role by name."""
        from app.modules.roles.service import RoleService
        from app.modules.roles.schema import RoleName

        service = RoleService(db_session)
        result = service.get_role_by_name(RoleName.CANDIDATE)

        assert result is not None
        assert result.role_name == "candidate"

    def test_get_all_roles(self, db_session, test_role, test_admin_role):
        """Test getting all roles with pagination."""
        from app.modules.roles.service import RoleService

        service = RoleService(db_session)
        result = service.get_all_roles(skip=0, limit=10)

        assert len(result) >= 2

    def test_get_all_roles_no_pagination(self, db_session, test_role, test_admin_role):
        """Test getting all roles without pagination."""
        from app.modules.roles.service import RoleService

        service = RoleService(db_session)
        result = service.get_all_roles_no_pagination()

        assert len(result) >= 2
        assert isinstance(result, list)

    def test_get_roles_count(self, db_session, test_role, test_admin_role):
        """Test counting total roles."""
        from app.modules.roles.service import RoleService

        service = RoleService(db_session)
        count = service.get_roles_count()

        assert count >= 2

    def test_update_role(self, db_session, test_role):
        """Test updating a role."""
        from app.modules.roles.service import RoleService
        from app.modules.roles.schema import RoleUpdate
        from app.modules.roles.schema import RoleName

        service = RoleService(db_session)
        update_data = RoleUpdate(
            role_name=RoleName.SUPERUSER,
            description="Updated description",
        )

        result = service.update_role(test_role.role_id, update_data)

        assert result is not None
        assert result.role_name == "superuser"
        assert result.description == "Updated description"

    def test_update_nonexistent_role(self, db_session):
        """Test updating non-existent role returns None."""
        from app.modules.roles.service import RoleService
        from app.modules.roles.schema import RoleUpdate

        service = RoleService(db_session)
        fake_id = uuid4()
        update_data = RoleUpdate(description="New description")

        result = service.update_role(fake_id, update_data)

        assert result is None

    def test_delete_role(self, db_session, test_role):
        """Test soft deleting a role."""
        from app.modules.roles.service import RoleService

        service = RoleService(db_session)
        result = service.delete_role(test_role.role_id)

        assert result is True

        # Verify role is marked as deleted
        role = service.get_role(test_role.role_id)
        assert role is not None
        assert role.is_deleted == True

    def test_delete_nonexistent_role(self, db_session):
        """Test deleting non-existent role returns False."""
        from app.modules.roles.service import RoleService

        service = RoleService(db_session)
        fake_id = uuid4()
        result = service.delete_role(fake_id)

        assert result is False


class TestRoleRepository:
    """Tests for RoleRepository class."""

    def test_create(self, db_session):
        """Test creating a role in repository."""
        from app.modules.roles.repository import RoleRepository
        from app.modules.roles.schema import RoleCreate
        from app.modules.roles.schema import RoleName

        repo = RoleRepository(db_session)
        role_data = RoleCreate(
            role_name=RoleName.RECRUITER,
            description="Recruiter role",
        )

        result = repo.create(role_data)

        assert result is not None
        assert result.role_name == "recruiter"

    def test_get_by_id(self, db_session, test_role):
        """Test getting role by ID."""
        from app.modules.roles.repository import RoleRepository

        repo = RoleRepository(db_session)
        result = repo.get_by_id(test_role.role_id)

        assert result is not None
        assert result.role_id == test_role.role_id

    def test_get_by_name(self, db_session, test_role):
        """Test getting role by name."""
        from app.modules.roles.repository import RoleRepository
        from app.modules.roles.schema import RoleName

        repo = RoleRepository(db_session)
        result = repo.get_by_name(RoleName.CANDIDATE)

        assert result is not None
        assert result.role_name == "candidate"

    def test_get_all(self, db_session, test_role, test_admin_role):
        """Test getting all roles."""
        from app.modules.roles.repository import RoleRepository

        repo = RoleRepository(db_session)
        result = repo.get_all(skip=0, limit=10)

        assert len(result) >= 2

    def test_count(self, db_session, test_role, test_admin_role):
        """Test counting roles."""
        from app.modules.roles.repository import RoleRepository

        repo = RoleRepository(db_session)
        count = repo.count()

        assert count >= 2

    def test_update(self, db_session, test_role):
        """Test updating a role in repository."""
        from app.modules.roles.repository import RoleRepository
        from app.modules.roles.schema import RoleUpdate
        from app.modules.roles.schema import RoleName

        repo = RoleRepository(db_session)
        update_data = RoleUpdate(
            role_name=RoleName.CANDIDATE,  # type: ignore
            description="Candidate role updated",
        )

        result = repo.update(test_role.role_id, update_data)

        assert result is not None
        assert result.role_name == "candidate"

    def test_delete(self, db_session, test_role):
        """Test soft deleting a role."""
        from app.modules.roles.repository import RoleRepository

        repo = RoleRepository(db_session)
        result = repo.delete(test_role.role_id)

        assert result is True


class TestRoleRouter:
    """Tests for role endpoints."""

    def test_create_role(self, client, sample_role_data):
        """Test creating a role via API."""
        response = client.post("/api/v1/roles/", json=sample_role_data)

        assert response.status_code == 200
        data = response.json()
        assert data["role_name"] == sample_role_data["role_name"]
        assert data["description"] == sample_role_data["description"]

    def test_get_all_roles(self, client, test_role, test_admin_role):
        """Test getting all roles via API."""
        response = client.get("/api/v1/roles/")

        assert response.status_code == 200
        data = response.json()
        assert "roles" in data
        assert "total" in data

    def test_get_all_roles_simple(self, client, test_role, test_admin_role):
        """Test getting all roles without pagination via API."""
        response = client.get("/api/v1/roles/all")

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 2
        # Check that role objects have expected fields
        for role in data:
            assert "role_id" in role
            assert "role_name" in role
            assert "description" in role

    def test_get_role_by_id(self, client, test_role):
        """Test getting role by ID via API."""
        response = client.get(f"/api/v1/roles/{test_role.role_id}")

        assert response.status_code == 200
        data = response.json()
        assert data["role_id"] == str(test_role.role_id)

    def test_get_role_by_name(self, client, test_role):
        """Test getting role by name via API."""
        response = client.get("/api/v1/roles/name/candidate")

        assert response.status_code == 200
        data = response.json()
        assert data["role_name"] == "candidate"

    def test_update_role(self, client, test_role):
        """Test updating a role via API."""
        update_data = {"description": "Updated role description"}
        response = client.put(f"/api/v1/roles/{test_role.role_id}", json=update_data)

        assert response.status_code == 200
        data = response.json()
        assert data["description"] == "Updated role description"

    def test_delete_role(self, client, test_role):
        """Test deleting a role via API."""
        response = client.delete(f"/api/v1/roles/{test_role.role_id}")

        assert response.status_code == 200
        assert "message" in response.json()

    def test_get_nonexistent_role(self, client):
        """Test getting non-existent role returns 404 or validation error."""
        fake_id = uuid4()
        response = client.get(f"/api/v1/roles/{fake_id}")
        # May return 404 or 422 depending on validation
        assert response.status_code in [404, 422]


class TestRoleSchemas:
    """Tests for role Pydantic schemas."""

    def test_role_create_schema(self):
        """Test RoleCreate schema validation."""
        from app.modules.roles.schema import RoleCreate, RoleName

        data = {"role_name": "system_administrator", "description": "Admin role"}
        role = RoleCreate(**data)  # type: ignore
        assert role.role_name == RoleName.SYSTEM_ADMINISTRATOR
        assert role.description == "Admin role"

    def test_role_update_schema(self):
        """Test RoleUpdate schema validation."""
        from app.modules.roles.schema import RoleUpdate, RoleName

        data = {"role_name": "superuser", "description": "HR role updated"}
        role = RoleUpdate(**data)  # type: ignore
        assert role.role_name == RoleName.SUPERUSER
        assert role.description == "HR role updated"

    def test_role_response_schema(self):
        """Test RoleResponse schema."""
        from app.modules.roles.schema import RoleResponse, RoleName

        data = {
            "role_id": uuid4(),
            "role_name": "recruiter",
            "description": "Manager role",
            "is_deleted": False,
            "deleted_at": None,
            "created_at": "2024-01-01T00:00:00",
            "updated_at": "2024-01-01T00:00:00",
        }
        response = RoleResponse(**data)
        assert response.role_name == RoleName.RECRUITER
        assert response.is_deleted is False

    def test_role_name_enum(self):
        """Test RoleName enum values."""
        from app.modules.roles.schema import RoleName

        assert RoleName.SYSTEM_ADMINISTRATOR.value == "system_administrator"
        assert RoleName.SUPERUSER.value == "superuser"
        assert RoleName.RECRUITER.value == "recruiter"
        assert RoleName.CANDIDATE.value == "candidate"
