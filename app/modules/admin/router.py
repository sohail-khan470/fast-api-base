from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID

from app.core.database import get_db
from app.core.security import get_current_user_from_token, verify_api_key
from app.modules.users.model import User
from app.modules.roles.schema import RoleName
from app.modules.admin.schema import (
    ModuleCreate, ModuleUpdate, ModuleResponse,
    PermissionKeyCreate, PermissionKeyUpdate, PermissionKeyResponse,
    PermissionCreate, PermissionUpdate, PermissionResponse, PermissionDetailResponse,
    RolePermissionCreate, RolePermissionBulkCreate, RolePermissionResponse, RolePermissionDetailResponse
)
from app.modules.admin.repository import (
    AdminModuleRepository,
    AdminPermissionKeyRepository,
    AdminPermissionRepository,
    AdminRolePermissionRepository
)

"""
Admin Management API

SECURITY REQUIREMENTS:
All endpoints in this module require DUAL authentication:
1. API-Key header with valid internal API key (from INTERNAL_API_KEY env var)
2. Valid access_token cookie with ADMIN role

Example request:
    GET /api/v1/admin/modules
    Headers:
        API-Key: 5f3678a3-4f5e-6d7e-8f9a-1b2c3d4e5f6g
    Cookie:
        access_token=<jwt_token>
"""

router = APIRouter(prefix="/admin", tags=["Admin Management"])


def require_admin_access(
    api_key: str = Depends(verify_api_key),
    current_user: User = Depends(get_current_user_from_token),
    db: Session = Depends(get_db)
):
    """
    Dependency to check if request has valid API key AND user is admin.
    Requires both:
    1. Valid API-Key header
    2. Valid JWT token with ADMIN role
    """
    from app.modules.roles.repository import RoleRepository
    
    # Verify user has admin role (system_administrator or superuser)
    role_repo = RoleRepository(db)
    role = role_repo.get_by_id(current_user.role_id)
    
    allowed_roles = [RoleName.SYSTEM_ADMINISTRATOR.value, RoleName.SUPERUSER.value]
    if not role or role.role_name not in allowed_roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required. Only system_administrator and superuser roles are allowed."
        )
    
    return current_user


# ==================== MODULE MANAGEMENT ====================

@router.get("/modules", response_model=List[ModuleResponse])
def get_all_modules(
    db: Session = Depends(get_db),
    _: User = Depends(require_admin_access)
):
    """Get all modules (Admin only)"""
    repo = AdminModuleRepository(db)
    return repo.get_all()


@router.get("/modules/{module_id}", response_model=ModuleResponse)
def get_module(
    module_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin_access)
):
    """Get module by ID (Admin only)"""
    repo = AdminModuleRepository(db)
    module = repo.get_by_id(module_id)
    
    if not module:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Module not found"
        )
    return module


@router.post("/modules", response_model=ModuleResponse, status_code=status.HTTP_201_CREATED)
def create_module(
    data: ModuleCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin_access)
):
    """Create new module (Admin only)"""
    repo = AdminModuleRepository(db)
    
    try:
        return repo.create(data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.put("/modules/{module_id}", response_model=ModuleResponse)
def update_module(
    module_id: UUID,
    data: ModuleUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin_access)
):
    """Update module (Admin only)"""
    repo = AdminModuleRepository(db)
    module = repo.update(module_id, data)
    
    if not module:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Module not found"
        )
    return module


@router.delete("/modules/{module_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_module(
    module_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin_access)
):
    """Delete module (Admin only)"""
    repo = AdminModuleRepository(db)
    
    if not repo.delete(module_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Module not found"
        )


# ==================== PERMISSION KEY MANAGEMENT ====================

@router.get("/permission-keys", response_model=List[PermissionKeyResponse])
def get_all_permission_keys(
    db: Session = Depends(get_db),
    _: User = Depends(require_admin_access)
):
    """Get all permission keys (Admin only)"""
    repo = AdminPermissionKeyRepository(db)
    return repo.get_all()


@router.get("/permission-keys/{permission_key_id}", response_model=PermissionKeyResponse)
def get_permission_key(
    permission_key_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin_access)
):
    """Get permission key by ID (Admin only)"""
    repo = AdminPermissionKeyRepository(db)
    perm_key = repo.get_by_id(permission_key_id)
    
    if not perm_key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Permission key not found"
        )
    return perm_key


@router.post("/permission-keys", response_model=PermissionKeyResponse, status_code=status.HTTP_201_CREATED)
def create_permission_key(
    data: PermissionKeyCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin_access)
):
    """Create new permission key (Admin only)"""
    repo = AdminPermissionKeyRepository(db)
    
    try:
        return repo.create(data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.put("/permission-keys/{permission_key_id}", response_model=PermissionKeyResponse)
def update_permission_key(
    permission_key_id: UUID,
    data: PermissionKeyUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin_access)
):
    """Update permission key (Admin only)"""
    repo = AdminPermissionKeyRepository(db)
    perm_key = repo.update(permission_key_id, data)
    
    if not perm_key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Permission key not found"
        )
    return perm_key


@router.delete("/permission-keys/{permission_key_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_permission_key(
    permission_key_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin_access)
):
    """Delete permission key (Admin only)"""
    repo = AdminPermissionKeyRepository(db)
    
    if not repo.delete(permission_key_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Permission key not found"
        )


# ==================== PERMISSION MANAGEMENT ====================

@router.get("/permissions", response_model=List[PermissionDetailResponse])
def get_all_permissions(
    db: Session = Depends(get_db),
    _: User = Depends(require_admin_access)
):
    """Get all permissions with details (Admin only)"""
    repo = AdminPermissionRepository(db)
    return repo.get_detailed_permissions()


@router.get("/permissions/{permission_id}", response_model=PermissionResponse)
def get_permission(
    permission_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin_access)
):
    """Get permission by ID (Admin only)"""
    repo = AdminPermissionRepository(db)
    permission = repo.get_by_id(permission_id)
    
    if not permission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Permission not found"
        )
    return permission


@router.post("/permissions", response_model=PermissionResponse, status_code=status.HTTP_201_CREATED)
def create_permission(
    data: PermissionCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin_access)
):
    """Create new permission (Admin only)"""
    repo = AdminPermissionRepository(db)
    
    try:
        return repo.create(data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.put("/permissions/{permission_id}", response_model=PermissionResponse)
def update_permission(
    permission_id: UUID,
    data: PermissionUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin_access)
):
    """Update permission (Admin only)"""
    repo = AdminPermissionRepository(db)
    permission = repo.update(permission_id, data)
    
    if not permission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Permission not found"
        )
    return permission


@router.delete("/permissions/{permission_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_permission(
    permission_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin_access)
):
    """Delete permission (Admin only)"""
    repo = AdminPermissionRepository(db)
    
    if not repo.delete(permission_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Permission not found"
        )


# ==================== ROLE PERMISSION MANAGEMENT ====================

@router.get("/role-permissions", response_model=List[RolePermissionDetailResponse])
def get_all_role_permissions(
    role_id: UUID = None,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin_access)
):
    """Get all role-permission mappings (Admin only). Optional filter by role_id."""
    repo = AdminRolePermissionRepository(db)
    return repo.get_detailed_role_permissions(role_id)


@router.post("/role-permissions", response_model=RolePermissionResponse, status_code=status.HTTP_201_CREATED)
def create_role_permission(
    data: RolePermissionCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin_access)
):
    """Assign permission to role (Admin only)"""
    repo = AdminRolePermissionRepository(db)
    
    try:
        return repo.create(data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/role-permissions/bulk", status_code=status.HTTP_201_CREATED)
def create_role_permissions_bulk(
    data: RolePermissionBulkCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin_access)
):
    """Assign multiple permissions to role at once (Admin only)"""
    repo = AdminRolePermissionRepository(db)
    created = repo.create_bulk(data.role_id, data.permission_ids)
    
    return {
        "message": f"Successfully assigned {len(created)} permissions to role",
        "created_count": len(created)
    }


@router.delete("/role-permissions", status_code=status.HTTP_204_NO_CONTENT)
def delete_role_permission(
    role_id: UUID,
    permission_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin_access)
):
    """Remove permission from role (Admin only)"""
    repo = AdminRolePermissionRepository(db)
    
    if not repo.delete(role_id, permission_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role-permission mapping not found"
        )


@router.delete("/role-permissions/role/{role_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_all_role_permissions(
    role_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin_access)
):
    """Remove all permissions from role (Admin only)"""
    repo = AdminRolePermissionRepository(db)
    deleted = repo.delete_all_for_role(role_id)
    
    return {"message": f"Deleted {deleted} permission mappings"}
