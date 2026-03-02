from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from uuid import UUID


# ---------------------------
# CREATE
# ---------------------------
class CategoryCreate(BaseModel):
    """Schema for creating a new category"""

    category_name: str
    ssyk_code: Optional[str] = None
    description: Optional[str] = None
    icon_name: Optional[str] = None
    is_active: Optional[bool] = True


# ---------------------------
# UPDATE
# ---------------------------
class CategoryUpdate(BaseModel):
    """Schema for updating a category"""

    category_name: Optional[str] = None
    ssyk_code: Optional[str] = None
    description: Optional[str] = None
    icon_name: Optional[str] = None
    is_active: Optional[bool] = None

    class Config:
        from_attributes = True


# ---------------------------
# RESPONSE
# ---------------------------
class CategoryResponse(BaseModel):
    """Schema for category response - matches Category model fields"""

    category_id: UUID
    category_name: str
    ssyk_code: Optional[str] = None
    description: Optional[str] = None
    icon_name: Optional[str] = None
    is_active: Optional[bool] = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True  # allows returning SQLAlchemy objects directly


# ---------------------------
# LIST / PAGINATION
# ---------------------------
class CategoryListResponse(BaseModel):
    categories: list[CategoryResponse]
    total: int
