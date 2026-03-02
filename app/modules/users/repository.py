# app/modules/users/repository.py
from sqlalchemy.orm import Session, joinedload
from typing import Optional, List
from app.modules.users.model import User
from app.modules.users.schema import UserCreate, GoogleUserCreate, UserUpdate
from app.core.security import hash_password
from uuid import UUID
from datetime import datetime


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, user: UserCreate) -> User:
        """Create a new user with email/password"""
        db_user = User(
            email=user.email,
            password_hash=hash_password(user.password) if user.password else None,
            first_name=user.first_name,
            last_name=user.last_name,
            role_id=user.role_id,
            org_unit_id=user.org_unit_id,
        )
        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)
        return db_user

    def get_by_id(self, user_id: UUID) -> Optional[User]:
        """Get user by UUID user_id"""
        return self.db.query(User).filter(User.user_id == user_id).first()

    def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email for authentication"""
        return (
            self.db.query(User)
            .filter(User.email == email)
            .filter(User.is_active == True)
            .filter(User.is_deleted == False)
            .first()
        )

    def get_by_external_id(self, external_id: str) -> Optional[User]:
        """Get user by Google external ID"""
        return (
            self.db.query(User)
            .filter(User.external_id == external_id)
            .filter(User.is_active == True)
            .filter(User.is_deleted == False)
            .first()
        )

    def create_google_user(self, google_user: GoogleUserCreate) -> User:
        """Create a new user from Google sign-in data"""
        db_user = User(
            email=google_user.email,
            external_id=google_user.external_id,
            password_hash=None,  # No password for Google users
            first_name=google_user.first_name,
            last_name=google_user.last_name,
            role_id=google_user.role_id,
            org_unit_id=None,  # Will be assigned later if needed
        )
        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)
        return db_user

    def link_google_account(self, user_id: UUID, external_id: str) -> Optional[User]:
        """Link Google external_id to existing user account"""
        user = self.get_by_id(user_id)
        if user:
            user.external_id = external_id  # type: ignore
            self.db.commit()
            self.db.refresh(user)
        return user

    def update_last_login(self, user_id: UUID) -> Optional[User]:
        """Update last login timestamp"""
        user = self.get_by_id(user_id)
        if user:
            user.last_login_at = datetime.utcnow()  # type: ignore
            self.db.commit()
            self.db.refresh(user)
        return user
        
    def update_user(self, user_id: UUID, user_update: UserUpdate) -> Optional[User]:
        """Update user information"""
        user = self.get_by_id(user_id)
        if not user:
            return None
            
        update_data = user_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(user, field, value)
            
        self.db.commit()
        self.db.refresh(user)
        return user
        
    def set_password(self, user_id: UUID, new_password: str) -> Optional[User]:
        """Set/update user password"""
        user = self.get_by_id(user_id)
        if user:
            user.password_hash = hash_password(new_password)  # type: ignore
            self.db.commit()
            self.db.refresh(user)
        return user
        
    def deactivate_user(self, user_id: UUID) -> bool:
        """Deactivate user account"""
        user = self.get_by_id(user_id)
        if user:
            user.is_active = False  # type: ignore
            self.db.commit()
            return True
        return False
        
    def get_all_active_users(self, skip: int = 0, limit: int = 100) -> List[User]:
        """Get all active users with pagination"""
        return (
            self.db.query(User)
            .filter(User.is_active == True)
            .filter(User.is_deleted == False)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def count_active_users(self) -> int:
        """Count total active users"""
        return (
            self.db.query(User)
            .filter(User.is_active == True)
            .filter(User.is_deleted == False)
            .count()
        )
