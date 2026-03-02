# app/modules/modules/repository.py
from sqlalchemy.orm import Session
from typing import Optional, List
from app.modules.modules.model import Module
from uuid import UUID


class ModuleRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, module_id: UUID) -> Optional[Module]:
        """Get module by ID"""
        return self.db.query(Module).filter(Module.module_id == module_id).first()

    def get_by_key(self, module_key: str) -> Optional[Module]:
        """Get module by key"""
        return (
            self.db.query(Module)
            .filter(Module.module_key == module_key)
            .filter(Module.is_active == True)
            .first()
        )

    def get_all_active(self) -> List[Module]:
        """Get all active modules"""
        return (
            self.db.query(Module)
            .filter(Module.is_active == True)
            .order_by(Module.sort_order)
            .all()
        )

    def get_modules_for_role(self, role_id: UUID) -> List[Module]:
        """Get modules accessible to a specific role"""
        from app.modules.permissions.model import Permission, RolePermission
        
        return (
            self.db.query(Module)
            .join(Permission, Permission.module_id == Module.module_id)
            .join(RolePermission, RolePermission.permission_id == Permission.permission_id)
            .filter(RolePermission.role_id == role_id)
            .filter(Module.is_active == True)
            .filter(Permission.is_active == True)
            .distinct()
            .order_by(Module.sort_order)
            .all()
        )