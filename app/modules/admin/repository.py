from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID

from app.modules.modules.model import Module
from app.modules.permissions.model import Permission, PermissionKey, RolePermission
from app.modules.roles.model import Role
from app.modules.admin.schema import (
    ModuleCreate,
    ModuleUpdate,
    PermissionKeyCreate,
    PermissionKeyUpdate,
    PermissionCreate,
    PermissionUpdate,
    RolePermissionCreate,
)


class AdminModuleRepository:
    """Repository for admin module management"""

    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> List[Module]:
        return self.db.query(Module).order_by(Module.sort_order).all()

    def get_by_id(self, module_id: UUID) -> Optional[Module]:
        return self.db.query(Module).filter(Module.module_id == module_id).first()

    def get_by_key(self, module_key: str) -> Optional[Module]:
        return self.db.query(Module).filter(Module.module_key == module_key).first()

    def create(self, data: ModuleCreate) -> Module:
        # Check if module_key already exists
        existing = self.get_by_key(data.module_key)
        if existing:
            raise ValueError(f"Module with key '{data.module_key}' already exists")

        module = Module(
            module_key=data.module_key,
            display_name=data.display_name,
            icon_name=data.icon_name,
            sort_order=data.sort_order,
            is_active=data.is_active,
        )
        self.db.add(module)
        self.db.commit()
        self.db.refresh(module)
        return module

    def update(self, module_id: UUID, data: ModuleUpdate) -> Optional[Module]:
        module = self.get_by_id(module_id)
        if not module:
            return None

        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(module, key, value)

        self.db.commit()
        self.db.refresh(module)
        return module

    def delete(self, module_id: UUID) -> bool:
        module = self.get_by_id(module_id)
        if not module:
            return False

        self.db.delete(module)
        self.db.commit()
        return True


class AdminPermissionKeyRepository:
    """Repository for admin permission key management"""

    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> List[PermissionKey]:
        return self.db.query(PermissionKey).order_by(PermissionKey.key_name).all()

    def get_by_id(self, permission_key_id: UUID) -> Optional[PermissionKey]:
        return (
            self.db.query(PermissionKey)
            .filter(PermissionKey.permission_key_id == permission_key_id)
            .first()
        )

    def get_by_name(self, key_name: str) -> Optional[PermissionKey]:
        return (
            self.db.query(PermissionKey)
            .filter(PermissionKey.key_name == key_name)
            .first()
        )

    def create(self, data: PermissionKeyCreate) -> PermissionKey:
        existing = self.get_by_name(data.key_name)
        if existing:
            raise ValueError(f"Permission key '{data.key_name}' already exists")

        perm_key = PermissionKey(key_name=data.key_name, description=data.description)
        self.db.add(perm_key)
        self.db.commit()
        self.db.refresh(perm_key)
        return perm_key

    def update(
        self, permission_key_id: UUID, data: PermissionKeyUpdate
    ) -> Optional[PermissionKey]:
        perm_key = self.get_by_id(permission_key_id)
        if not perm_key:
            return None

        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(perm_key, key, value)

        self.db.commit()
        self.db.refresh(perm_key)
        return perm_key

    def delete(self, permission_key_id: UUID) -> bool:
        perm_key = self.get_by_id(permission_key_id)
        if not perm_key:
            return False

        self.db.delete(perm_key)
        self.db.commit()
        return True


class AdminPermissionRepository:
    """Repository for admin permission management"""

    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> List[Permission]:
        return self.db.query(Permission).all()

    def get_by_id(self, permission_id: UUID) -> Optional[Permission]:
        return (
            self.db.query(Permission)
            .filter(Permission.permission_id == permission_id)
            .first()
        )

    def get_by_module_and_key(
        self, module_id: UUID, permission_key_id: UUID
    ) -> Optional[Permission]:
        return (
            self.db.query(Permission)
            .filter(
                Permission.module_id == module_id,
                Permission.permission_key_id == permission_key_id,
            )
            .first()
        )

    def get_detailed_permissions(self) -> List[dict]:
        """Get permissions with module and key details"""
        from sqlalchemy import select

        query = (
            self.db.query(
                Permission.permission_id,
                Module.module_key,
                Module.display_name.label("module_name"),
                PermissionKey.key_name.label("permission_key"),
                Permission.display_name,
                Permission.is_active,
                Permission.created_at,
            )
            .join(Module, Permission.module_id == Module.module_id)
            .join(
                PermissionKey,
                Permission.permission_key_id == PermissionKey.permission_key_id,
            )
            .order_by(Module.sort_order, PermissionKey.key_name)
        )

        return [
            {
                "permission_id": row.permission_id,
                "module_key": row.module_key,
                "module_name": row.module_name,
                "permission_key": row.permission_key,
                "display_name": row.display_name,
                "is_active": row.is_active,
                "created_at": row.created_at,
            }
            for row in query.all()
        ]

    def create(self, data: PermissionCreate) -> Permission:
        # Check if this combination already exists
        existing = self.get_by_module_and_key(data.module_id, data.permission_key_id)
        if existing:
            raise ValueError(
                "Permission with this module and key combination already exists"
            )

        permission = Permission(
            module_id=data.module_id,
            permission_key_id=data.permission_key_id,
            display_name=data.display_name,
            is_active=data.is_active,
        )
        self.db.add(permission)
        self.db.commit()
        self.db.refresh(permission)
        return permission

    def update(
        self, permission_id: UUID, data: PermissionUpdate
    ) -> Optional[Permission]:
        permission = self.get_by_id(permission_id)
        if not permission:
            return None

        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(permission, key, value)

        self.db.commit()
        self.db.refresh(permission)
        return permission

    def delete(self, permission_id: UUID) -> bool:
        permission = self.get_by_id(permission_id)
        if not permission:
            return False

        self.db.delete(permission)
        self.db.commit()
        return True


class AdminRolePermissionRepository:
    """Repository for admin role-permission management"""

    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> List[RolePermission]:
        return self.db.query(RolePermission).all()

    def get_by_role(self, role_id: UUID) -> List[RolePermission]:
        return (
            self.db.query(RolePermission)
            .filter(RolePermission.role_id == role_id)
            .all()
        )

    def get_by_permission(self, permission_id: UUID) -> List[RolePermission]:
        return (
            self.db.query(RolePermission)
            .filter(RolePermission.permission_id == permission_id)
            .all()
        )

    def get_detailed_role_permissions(
        self, role_id: Optional[UUID] = None
    ) -> List[dict]:
        """Get role permissions with full details"""
        query = (
            self.db.query(
                RolePermission.role_id,
                Role.role_name,
                RolePermission.permission_id,
                Module.display_name.label("module_name"),
                PermissionKey.key_name.label("permission_key"),
                Permission.display_name.label("permission_display_name"),
            )
            .join(Role, RolePermission.role_id == Role.role_id)
            .join(Permission, RolePermission.permission_id == Permission.permission_id)
            .join(Module, Permission.module_id == Module.module_id)
            .join(
                PermissionKey,
                Permission.permission_key_id == PermissionKey.permission_key_id,
            )
        )

        if role_id:
            query = query.filter(RolePermission.role_id == role_id)

        query = query.order_by(
            Role.role_name, Module.sort_order, PermissionKey.key_name
        )

        return [
            {
                "role_id": row.role_id,
                "role_name": row.role_name,
                "permission_id": row.permission_id,
                "module_name": row.module_name,
                "permission_key": row.permission_key,
                "permission_display_name": row.permission_display_name,
            }
            for row in query.all()
        ]

    def exists(self, role_id: UUID, permission_id: UUID) -> bool:
        return (
            self.db.query(RolePermission)
            .filter(
                RolePermission.role_id == role_id,
                RolePermission.permission_id == permission_id,
            )
            .first()
            is not None
        )

    def create(self, data: RolePermissionCreate) -> RolePermission:
        if self.exists(data.role_id, data.permission_id):
            raise ValueError("This role-permission mapping already exists")

        role_perm = RolePermission(
            role_id=data.role_id, permission_id=data.permission_id
        )
        self.db.add(role_perm)
        self.db.commit()
        return role_perm

    def create_bulk(
        self, role_id: UUID, permission_ids: List[UUID]
    ) -> List[RolePermission]:
        """Create multiple role-permission mappings at once"""
        created = []
        for permission_id in permission_ids:
            if not self.exists(role_id, permission_id):
                role_perm = RolePermission(role_id=role_id, permission_id=permission_id)
                self.db.add(role_perm)
                created.append(role_perm)

        self.db.commit()
        return created

    def delete(self, role_id: UUID, permission_id: UUID) -> bool:
        role_perm = (
            self.db.query(RolePermission)
            .filter(
                RolePermission.role_id == role_id,
                RolePermission.permission_id == permission_id,
            )
            .first()
        )

        if not role_perm:
            return False

        self.db.delete(role_perm)
        self.db.commit()
        return True

    def delete_all_for_role(self, role_id: UUID) -> int:
        """Delete all permissions for a role"""
        deleted = (
            self.db.query(RolePermission)
            .filter(RolePermission.role_id == role_id)
            .delete()
        )
        self.db.commit()
        return deleted
