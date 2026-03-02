from pydantic import BaseModel, Field
from typing import Optional, List
from uuid import UUID
from datetime import datetime


# Module Schemas
class ModuleBase(BaseModel):
    module_key: str = Field(..., max_length=50)
    display_name: str = Field(..., max_length=100)
    icon_name: Optional[str] = Field(None, max_length=50)
    sort_order: int = Field(default=0)
    is_active: bool = Field(default=True)


class ModuleCreate(ModuleBase):
    pass


class ModuleUpdate(BaseModel):
    module_key: Optional[str] = Field(None, max_length=50)
    display_name: Optional[str] = Field(None, max_length=100)
    icon_name: Optional[str] = Field(None, max_length=50)
    sort_order: Optional[int] = None
    is_active: Optional[bool] = None


class ModuleResponse(ModuleBase):
    module_id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Permission Key Schemas
class PermissionKeyBase(BaseModel):
    key_name: str = Field(..., max_length=100)
    description: Optional[str] = None


class PermissionKeyCreate(PermissionKeyBase):
    pass


class PermissionKeyUpdate(BaseModel):
    key_name: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None


class PermissionKeyResponse(PermissionKeyBase):
    permission_key_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True


# Permission Schemas
class PermissionBase(BaseModel):
    module_id: UUID
    permission_key_id: UUID
    display_name: Optional[str] = Field(None, max_length=255)
    is_active: bool = Field(default=True)


class PermissionCreate(PermissionBase):
    pass


class PermissionUpdate(BaseModel):
    module_id: Optional[UUID] = None
    permission_key_id: Optional[UUID] = None
    display_name: Optional[str] = Field(None, max_length=255)
    is_active: Optional[bool] = None


class PermissionResponse(PermissionBase):
    permission_id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PermissionDetailResponse(BaseModel):
    permission_id: UUID
    module_key: str
    module_name: str
    permission_key: str
    display_name: Optional[str]
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# Role Permission Schemas
class RolePermissionBase(BaseModel):
    role_id: UUID
    permission_id: UUID


class RolePermissionCreate(RolePermissionBase):
    pass


class RolePermissionBulkCreate(BaseModel):
    role_id: UUID
    permission_ids: List[UUID]


class RolePermissionResponse(BaseModel):
    role_id: UUID
    permission_id: UUID

    class Config:
        from_attributes = True


class RolePermissionDetailResponse(BaseModel):
    role_id: UUID
    role_name: str
    permission_id: UUID
    module_name: str
    permission_key: str
    permission_display_name: Optional[str]

    class Config:
        from_attributes = True
