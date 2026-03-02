# app/modules/users/service.py
from sqlalchemy.orm import Session
from app.modules.users.schema import UserCreate, GoogleUserCreate
from app.modules.users.repository import UserRepository
from uuid import UUID


class UserService:
    def __init__(self, db: Session):
        self.repo = UserRepository(db)

    def create_user(self, user: UserCreate):
        """Create a new user with email/password"""
        return self.repo.create(user)

    def get_user(self, user_id: UUID):
        """Get user by UUID"""
        return self.repo.get_by_id(user_id)

    # Google Sign-in methods
    def google_signin(self, google_user: GoogleUserCreate):
        """
        Handle Google sign-in:
        1. If user exists by external_id (Google ID), return them
        2. If user exists by email, link external_id and return them
        3. Create new Google user
        """
        # Check if user exists by external_id (Google ID)
        user = self.repo.get_by_external_id(google_user.external_id)
        if user:
            # Update last login
            self.repo.update_last_login(user.user_id)  # type: ignore
            return user

        # Check if user exists by email (may have signed up with email/password before)
        user = self.repo.get_by_email(google_user.email)
        if user:
            # Link Google account to existing user
            self.repo.link_google_account(user.user_id, google_user.external_id)  # type: ignore
            self.repo.update_last_login(user.user_id)  # type: ignore
            return user

        # Create new Google user
        return self.repo.create_google_user(google_user)

    def link_google_account(self, user_id: UUID, external_id: str):
        """Link Google account to existing user"""
        return self.repo.link_google_account(user_id, external_id)
