# app/modules/roles/service.py
from sqlalchemy.orm import Session
from app.modules.roles.schema import RoleCreate, RoleUpdate, RoleResponse
from app.modules.roles.repository import RoleRepository
from uuid import UUID
from typing import Optional, List


class RoleService:
    def __init__(self, db: Session):
        self.repo = RoleRepository(db)

    def create_role(self, role: RoleCreate) -> RoleResponse:
        """Create a new role"""
        return self.repo.create(role)

    def get_role(self, id: UUID) -> Optional[RoleResponse]:
        """Get role by UUID"""
        return self.repo.get_by_id(id)

    def get_role_by_name(self, name) -> Optional[RoleResponse]:
        """Get role by name"""
        return self.repo.get_by_name(name)

    def get_all_roles(
        self, skip: int = 0, limit: int = 100, include_deleted: bool = False
    ) -> List[RoleResponse]:
        """Get all roles with pagination"""
        roles = self.repo.get_all(skip, limit, include_deleted)
        return [RoleResponse.model_validate(role) for role in roles]

    def get_all_roles_no_pagination(self) -> List[RoleResponse]:
        """Get all roles without pagination"""
        roles = self.repo.get_all(0, 1000, False)
        return [RoleResponse.model_validate(role) for role in roles]

    def get_roles_count(self, include_deleted: bool = False) -> int:
        """Count total roles"""
        return self.repo.count(include_deleted)

    def update_role(self, id: UUID, role_update: RoleUpdate) -> Optional[RoleResponse]:
        """Update a role"""
        return self.repo.update(id, role_update)

    def delete_role(self, id: UUID) -> bool:
        """Soft delete a role"""
        return self.repo.delete(id)
