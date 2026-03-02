# app/modules/categories/service.py
from sqlalchemy.orm import Session
from app.modules.categories.schema import (
    CategoryCreate,
    CategoryUpdate,
    CategoryResponse,
    CategoryListResponse,
)
from app.modules.categories.repository import CategoryRepository
from uuid import UUID
from typing import Optional, List


class CategoryService:
    def __init__(self, db: Session):
        self.repo = CategoryRepository(db)

    def create_category(self, category_data: CategoryCreate) -> CategoryResponse:
        """Create a new category"""
        category = self.repo.create(category_data)
        return CategoryResponse.model_validate(category)

    def get_category(self, category_id: UUID) -> Optional[CategoryResponse]:
        """Get category by UUID"""
        category = self.repo.get_by_id(category_id)
        if category:
            return CategoryResponse.model_validate(category)
        return None

    def get_category_by_name(self, category_name: str) -> Optional[CategoryResponse]:
        """Get category by name"""
        category = self.repo.get_by_name(category_name)
        if category:
            return CategoryResponse.model_validate(category)
        return None

    def get_all_categories(
        self, skip: int = 0, limit: int = 100, include_inactive: bool = False
    ) -> List[CategoryResponse]:
        """Get all categories with pagination"""
        categories = self.repo.get_all(skip, limit, include_inactive)
        return [CategoryResponse.model_validate(cat) for cat in categories]

    def get_categories_count(self, include_inactive: bool = False) -> int:
        """Count total categories"""
        return self.repo.count(include_inactive)

    def update_category(
        self, category_id: UUID, category_update: CategoryUpdate
    ) -> Optional[CategoryResponse]:
        """Update a category"""
        category = self.repo.update(category_id, category_update)
        if category:
            return CategoryResponse.model_validate(category)
        return None

    def delete_category(self, category_id: UUID) -> bool:
        """Soft delete a category (deactivate)"""
        return self.repo.delete(category_id)
