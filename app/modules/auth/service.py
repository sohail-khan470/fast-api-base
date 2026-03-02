import sys
import os
from pathlib import Path

# Add project root to path for direct execution
if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent.parent.parent.parent
    sys.path.insert(0, str(project_root))

from urllib.parse import urlencode
from typing import Optional
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.core.security import verify_password
from app.modules.users.repository import UserRepository
from app.modules.users.schema import UserResponse
from app.modules.users.model import User

settings = get_settings()

GOOGLE_AUTH_BASE_URL = "https://accounts.google.com/o/oauth2/v2/auth"


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.user_repo = UserRepository(db)

    def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """
        Authenticate user with email and password.
        Returns User model if successful, None otherwise.
        """
        user = self.user_repo.get_by_email(email)
        if not user:
            return None
            
        if user.password_hash is None:
            # User signed up with Google, no password
            return None
            
        if not user.is_active or user.is_deleted:
            return None
            
        if not verify_password(password, user.password_hash):
            return None
            
        return user

    def get_user_by_id(self, user_id):
        """Get user by ID"""
        return self.user_repo.get_by_id(user_id)

    def get_user_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        return self.user_repo.get_by_email(email)

    def get_user_by_external_id(self, external_id: str) -> Optional[User]:
        """Get user by Google external ID"""
        return self.user_repo.get_by_external_id(external_id)

    def update_last_login(self, user_id) -> Optional[User]:
        """Update user's last login timestamp"""
        return self.user_repo.update_last_login(user_id)


class GoogleOAuthService:
    @staticmethod
    def get_auth_url() -> str:
        """Generate Google OAuth authorization URL"""
        params = {
            "client_id": settings.GOOGLE_CLIENT_ID,
            "redirect_uri": settings.GOOGLE_REDIRECT_URI,
            "response_type": "code",
            "scope": "openid email profile",
            "access_type": "offline",
            "prompt": "consent",
        }

        return f"{GOOGLE_AUTH_BASE_URL}?{urlencode(params)}"

    @staticmethod
    def build_callback_params(
        client_id: str,
        client_secret: str, 
        redirect_uri: str,
        code: str
    ) -> dict:
        """Build parameters for Google token exchange"""
        return {
            "code": code,
            "client_id": client_id,
            "client_secret": client_secret,
            "redirect_uri": redirect_uri,
            "grant_type": "authorization_code",
        }


if __name__ == "__main__":
    print("This is a service module and should not be run directly.")
    print("Import and use the AuthService and GoogleOAuthService classes in your application.")
    print("Example: from app.modules.auth.service import AuthService")
