from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional
from uuid import UUID


# ---------------------------
# GOOGLE SIGN-IN
# ---------------------------
class GoogleUserCreate(BaseModel):
    """Schema for creating/updating user via Google sign-in"""

    email: EmailStr
    external_id: str  # Google's unique user ID
    first_name: str
    last_name: str
    role_id: UUID


# ---------------------------
# CREATE
# ---------------------------
class UserCreate(BaseModel):
    """Schema for creating user with email/password"""

    email: EmailStr
    password: Optional[str] = None  # Optional for Google sign-in users
    first_name: str
    last_name: str
    role_id: UUID
    org_unit_id: Optional[UUID] = None


# ---------------------------
# UPDATE
# ---------------------------
class UserUpdate(BaseModel):
    """Schema for updating user information"""

    email: Optional[EmailStr] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    role_id: Optional[UUID] = None
    org_unit_id: Optional[UUID] = None
    is_external_consultant: Optional[bool] = None
    mfa_enabled: Optional[bool] = None
    is_active: Optional[bool] = None


# ---------------------------
# RESPONSE
# ---------------------------
class UserResponse(BaseModel):
    """Schema for user response - matches User model fields"""

    user_id: UUID
    external_id: Optional[str] = None
    email: EmailStr
    password_hash: Optional[str] = None  # Nullable for Google sign-in users
    first_name: str
    last_name: str
    role_id: UUID
    org_unit_id: Optional[UUID] = None
    is_external_consultant: bool
    mfa_enabled: bool
    last_login_at: Optional[datetime] = None
    is_active: bool
    is_deleted: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True  # allows returning SQLAlchemy objects directly


# ---------------------------
# LIST / PAGINATION
# ---------------------------
class UserListResponse(BaseModel):
    users: list[UserResponse]
    total: int


# ---------------------------
# USER CONTACT UPDATE
# ---------------------------
class UserContactUpdate(BaseModel):
    """Schema for updating user contact information"""
    
    email: Optional[str] = None
    phone_number: Optional[str] = None  # Note: This field would need to be added to User model
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    
    class Config:
        from_attributes = True


class UserInfoResponse(BaseModel):
    """Schema for user information response"""
    
    user_id: str
    email: str
    first_name: str
    last_name: str
    phone_number: Optional[str] = None  # Note: This field would need to be added to User model
    role: str
    is_active: bool
    
    class Config:
        from_attributes = True
