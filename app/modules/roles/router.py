from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional, List

from app.core.database import get_db
from app.modules.roles.schema import (
    RoleCreate,
    RoleUpdate,
    RoleResponse,
    RoleListResponse,
    RoleName,
)
from app.modules.roles.service import RoleService
from uuid import UUID

router = APIRouter(prefix="/roles", tags=["Roles"])


def get_role_service(db: Session = Depends(get_db)):
    return RoleService(db)


@router.post("/", response_model=RoleResponse)
def create_role(role: RoleCreate, service: RoleService = Depends(get_role_service)):
    """Create a new role"""
    return service.create_role(role)


@router.get("/", response_model=RoleListResponse)
def get_all_roles(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of records to return"),
    include_deleted: bool = Query(False, description="Include deleted roles"),
    service: RoleService = Depends(get_role_service),
):
    """Get all roles with pagination"""
    roles = service.get_all_roles(skip, limit, include_deleted)
    total = service.get_roles_count(include_deleted)
    return RoleListResponse(roles=roles, total=total)


@router.get("/all", response_model=List[RoleResponse])
def get_all_roles_simple(service: RoleService = Depends(get_role_service)):
    """Get all roles without pagination"""
    return service.get_all_roles_no_pagination()


@router.get("/{id}", response_model=RoleResponse)
def get_role(id: UUID, service: RoleService = Depends(get_role_service)):
    """Get role by ID"""
    role = service.get_role(id)
    if not role:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")
    return role


@router.get("/name/{name}", response_model=RoleResponse)
def get_role_by_name(name: RoleName, service: RoleService = Depends(get_role_service)):
    """Get role by name"""
    role = service.get_role_by_name(name)
    if not role:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")
    return role


@router.put("/{id}", response_model=RoleResponse)
def update_role(
    id: UUID,
    role_update: RoleUpdate,
    service: RoleService = Depends(get_role_service),
):
    """Update a role"""
    return service.update_role(id, role_update)


@router.delete("/{id}")
def delete_role(id: UUID, service: RoleService = Depends(get_role_service)):
    """Soft delete a role"""
    success = service.delete_role(id)
    if success:
        return {"message": "Role deleted successfully"}
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")
