from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List
from uuid import UUID

from app.modules.users.schema import UserResponse


class TokenData(BaseModel):
    """Token payload data"""

    user_id: Optional[UUID] = None
    email: Optional[str] = None
    exp: Optional[datetime] = None


class LoginRequest(BaseModel):
    """Login request schema for email/password"""

    email: EmailStr
    password: str


# Google OAuth schemas
class GoogleAuthURLResponse(BaseModel):
    """Google OAuth URL response"""

    auth_url: str
    redirect_uri: str


# Enhanced user info for login responses
class UserInfo(BaseModel):
    """Enhanced user information for login response"""

    user_id: UUID
    email: str
    full_name: str
    role: dict  # {"role_id": UUID, "name": str}
    org_unit_id: Optional[UUID] = None
    mfa_enabled: bool


class ModuleInfo(BaseModel):
    """Module information for access control"""

    id: UUID
    key: str
    name: str
    icon: Optional[str] = None
    order: int


class AccessControl(BaseModel):
    """Access control information with modules and permissions"""

    modules: List[ModuleInfo]
    permissions: List[str]


class AuthInfo(BaseModel):
    """Authentication info"""

    access_token: str
    token_type: str = ""
    message: str = "Authentication successful"


class LoginResponse(BaseModel):
    """Enhanced login response with user and access control info"""

    user: UserInfo
    access_control: AccessControl
    access_token: Optional[str] = None


class UserLoginSchema(BaseModel):
    """Schema for user login (alias for backward compatibility)"""

    email: EmailStr
    password: str
