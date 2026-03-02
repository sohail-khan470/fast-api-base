# app/modules/permissions/repository.py
from sqlalchemy.orm import Session
from typing import Optional, List
from app.modules.permissions.model import Permission, PermissionKey, RolePermission
from uuid import UUID


class PermissionRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_permission_keys_for_role(self, role_id: UUID) -> List[str]:
        """Get all permission keys for a specific role"""
        return (
            self.db.query(PermissionKey.key_name)
            .join(Permission, Permission.permission_key_id == PermissionKey.permission_key_id)
            .join(RolePermission, RolePermission.permission_id == Permission.permission_id)
            .filter(RolePermission.role_id == role_id)
            .filter(Permission.is_active == True)
            .all()
        )

    def get_permission_by_id(self, permission_id: UUID) -> Optional[Permission]:
        """Get permission by ID"""
        return self.db.query(Permission).filter(Permission.permission_id == permission_id).first()

    def get_permission_key_by_name(self, key_name: str) -> Optional[PermissionKey]:
        """Get permission key by name"""
        return self.db.query(PermissionKey).filter(PermissionKey.key_name == key_name).first()

    def user_has_permission(self, role_id: UUID, permission_key: str) -> bool:
        """Check if a role has a specific permission"""
        result = (
            self.db.query(PermissionKey.key_name)
            .join(Permission, Permission.permission_key_id == PermissionKey.permission_key_id)
            .join(RolePermission, RolePermission.permission_id == Permission.permission_id)
            .filter(RolePermission.role_id == role_id)
            .filter(PermissionKey.key_name == permission_key)
            .filter(Permission.is_active == True)
            .first()
        )
        return result is not None

    def get_permissions_for_module(self, module_id: UUID, role_id: UUID) -> List[str]:
        """Get permissions for a specific module and role"""
        return (
            self.db.query(PermissionKey.key_name)
            .join(Permission, Permission.permission_key_id == PermissionKey.permission_key_id)
            .join(RolePermission, RolePermission.permission_id == Permission.permission_id)
            .filter(RolePermission.role_id == role_id)
            .filter(Permission.module_id == module_id)
            .filter(Permission.is_active == True)
            .all()
        )