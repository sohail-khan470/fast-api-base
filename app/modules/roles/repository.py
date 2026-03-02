# app/modules/roles/repository.py
from sqlalchemy.orm import Session
from app.modules.roles.model import Role
from app.modules.roles.schema import RoleCreate, RoleUpdate
from uuid import UUID


class RoleRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, role: RoleCreate):
        """Create a new role"""
        db_role = Role(
            role_name=role.role_name,
            description=role.description,
        )
        self.db.add(db_role)
        self.db.commit()
        self.db.refresh(db_role)
        return db_role

    def get_by_id(self, id: UUID):
        """Get role by UUID"""
        return self.db.query(Role).filter(Role.role_id == id).first()

    def get_by_name(self, name):
        """Get role by name"""
        return self.db.query(Role).filter(Role.role_name == name).first()

    def get_all(self, skip: int = 0, limit: int = 100, include_deleted: bool = False):
        """Get all roles with pagination"""
        query = self.db.query(Role).filter(Role.is_deleted == False)
        if include_deleted:
            query = self.db.query(Role)
        return query.offset(skip).limit(limit).all()

    def count(self, include_deleted: bool = False) -> int:
        """Count total roles"""
        query = self.db.query(Role).filter(Role.is_deleted == False)
        if include_deleted:
            query = self.db.query(Role)
        return query.count()

    def update(self, id: UUID, role_update: RoleUpdate):
        """Update a role"""
        db_role = self.get_by_id(id)
        if not db_role:
            return None

        update_data = role_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_role, field, value)

        self.db.commit()
        self.db.refresh(db_role)
        return db_role

    def delete(self, id: UUID):
        """Soft delete a role"""
        db_role = self.get_by_id(id)
        if not db_role:
            return False

        from datetime import datetime

        db_role.is_deleted = True  # type: ignore
        db_role.deleted_at = datetime.utcnow()  # type: ignore
        self.db.commit()
        return True
