from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from uuid import UUID


# ---------------------------
# CREATE
# ---------------------------
class LocationCreate(BaseModel):
    """Schema for creating a new location"""

    location_name: str = Field(..., max_length=100)
    address: Optional[str] = None
    city: Optional[str] = Field(None, max_length=100)
    postal_code: Optional[str] = Field(None, max_length=20)
    is_active: Optional[bool] = True


# ---------------------------
# UPDATE
# ---------------------------
class LocationUpdate(BaseModel):
    """Schema for updating location information"""

    location_name: Optional[str] = Field(None, max_length=100)
    address: Optional[str] = None
    city: Optional[str] = Field(None, max_length=100)
    postal_code: Optional[str] = Field(None, max_length=20)
    is_active: Optional[bool] = None


# ---------------------------
# RESPONSE
# ---------------------------
class LocationResponse(BaseModel):
    """Schema for location response - matches Location model fields"""

    location_id: UUID
    location_name: str
    address: Optional[str] = None
    city: Optional[str] = None
    postal_code: Optional[str] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ---------------------------
# LIST / PAGINATION
# ---------------------------
class LocationListResponse(BaseModel):
    """Schema for paginated location list response"""

    locations: list[LocationResponse]
    total: int
    skip: int
    limit: int


# ---------------------------
# DETAIL / INFO
# ---------------------------
class LocationInfoResponse(BaseModel):
    """Schema for basic location information"""

    location_id: UUID
    location_name: str
    city: Optional[str] = None
    is_active: bool

    class Config:
        from_attributes = True
