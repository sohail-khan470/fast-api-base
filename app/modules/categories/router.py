from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional, List
from uuid import UUID

from app.core.database import get_db
from app.modules.categories.schema import (
    CategoryCreate,
    CategoryUpdate,
    CategoryResponse,
    CategoryListResponse,
)
from app.modules.categories.service import CategoryService

router = APIRouter(prefix="/categories", tags=["Categories"])


def get_category_service(db: Session = Depends(get_db)):
    return CategoryService(db)


@router.post("/", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_category(
    category_data: CategoryCreate,
    service: CategoryService = Depends(get_category_service),
):
    """Create a new category"""
    return service.create_category(category_data)


@router.get("/", response_model=CategoryListResponse)
def get_all_categories(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of records to return"),
    include_inactive: bool = Query(False, description="Include inactive categories"),
    service: CategoryService = Depends(get_category_service),
):
    """Get all categories with pagination"""
    categories = service.get_all_categories(skip, limit, include_inactive)
    total = service.get_categories_count(include_inactive)
    return CategoryListResponse(categories=categories, total=total)


@router.get("/all", response_model=List[CategoryResponse])
def get_all_categories_simple(
    include_inactive: bool = Query(False, description="Include inactive categories"),
    service: CategoryService = Depends(get_category_service),
):
    """Get all categories without pagination"""
    return service.get_all_categories(0, 1000, include_inactive)


@router.get("/active", response_model=List[CategoryResponse])
def get_active_categories(
    service: CategoryService = Depends(get_category_service),
):
    """Get all active categories"""
    return service.get_all_categories(0, 1000, False)


@router.get("/{id}", response_model=CategoryResponse)
def get_category(
    id: UUID,
    service: CategoryService = Depends(get_category_service),
):
    """Get category by ID"""
    category = service.get_category(id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )
    return category


@router.get("/name/{category_name}", response_model=CategoryResponse)
def get_category_by_name(
    category_name: str,
    service: CategoryService = Depends(get_category_service),
):
    """Get category by name"""
    category = service.get_category_by_name(category_name)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )
    return category


@router.put("/{id}", response_model=CategoryResponse)
def update_category(
    id: UUID,
    category_update: CategoryUpdate,
    service: CategoryService = Depends(get_category_service),
):
    """Update a category"""
    updated_category = service.update_category(id, category_update)
    if not updated_category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )
    return updated_category


@router.delete("/{id}")
def delete_category(
    id: UUID,
    service: CategoryService = Depends(get_category_service),
):
    """Delete a category (deactivate)"""
    success = service.delete_category(id)
    if success:
        return {"message": "Category deleted successfully"}
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
    )
