# app/modules/categories/repository.py
from sqlalchemy.orm import Session
from typing import Optional, List
from app.modules.categories.model import Category
from app.modules.categories.schema import CategoryCreate, CategoryUpdate
from uuid import UUID


class CategoryRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, category_id: UUID) -> Optional[Category]:
        """Get category by ID"""
        return (
            self.db.query(Category).filter(Category.category_id == category_id).first()
        )

    def get_by_name(self, category_name: str) -> Optional[Category]:
        """Get category by name"""
        return (
            self.db.query(Category)
            .filter(Category.category_name == category_name)
            .first()
        )

    def get_all(
        self, skip: int = 0, limit: int = 100, include_inactive: bool = False
    ) -> List[Category]:
        """Get all categories with pagination"""
        query = self.db.query(Category)
        if not include_inactive:
            query = query.filter(Category.is_active == True)
        return (
            query.order_by(Category.category_name.asc()).offset(skip).limit(limit).all()
        )

    def count(self, include_inactive: bool = False) -> int:
        """Count total categories"""
        query = self.db.query(Category)
        if not include_inactive:
            query = query.filter(Category.is_active == True)
        return query.count()

    def create(self, category_data: CategoryCreate) -> Category:
        """Create a new category"""
        category = Category(**category_data.model_dump())
        self.db.add(category)
        self.db.commit()
        self.db.refresh(category)
        return category

    def update(
        self, category_id: UUID, category_update: CategoryUpdate
    ) -> Optional[Category]:
        """Update a category"""
        category = self.get_by_id(category_id)
        if not category:
            return None

        update_data = category_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(category, field, value)

        self.db.commit()
        self.db.refresh(category)
        return category

    def delete(self, category_id: UUID) -> bool:
        """Soft delete a category (deactivate)"""
        category = self.get_by_id(category_id)
        if not category:
            return False

        category.is_active = False
        self.db.commit()
        self.db.refresh(category)
        return True
