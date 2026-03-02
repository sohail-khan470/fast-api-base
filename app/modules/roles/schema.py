from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from uuid import UUID
from enum import Enum


class RoleName(str, Enum):
    """Enum representing possible role names"""

    SYSTEM_ADMINISTRATOR = "system_administrator"
    SUPERUSER = "superuser"
    RECRUITER = "recruiter"
    CANDIDATE = "candidate"


# ---------------------------
# CREATE
# ---------------------------
class RoleCreate(BaseModel):
    """Schema for creating a new role"""

    role_name: RoleName
    description: Optional[str] = None


# ---------------------------
# UPDATE
# ---------------------------
class RoleUpdate(BaseModel):
    """Schema for updating a role"""

    role_name: Optional[RoleName] = None
    description: Optional[str] = None

    class Config:
        from_attributes = True


# ---------------------------
# RESPONSE
# ---------------------------
class RoleResponse(BaseModel):
    """Schema for role response - matches Role model fields"""

    role_id: UUID
    role_name: RoleName
    description: Optional[str] = None
    is_deleted: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True  # allows returning SQLAlchemy objects directly


# ---------------------------
# LIST / PAGINATION
# ---------------------------
class RoleListResponse(BaseModel):
    roles: list[RoleResponse]
    total: int
