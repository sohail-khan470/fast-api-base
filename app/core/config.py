# app/core/config.py
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
from functools import lru_cache

# Navigate to project root (one level up from app/)
BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    # app
    ENV: str = "development"
    APP_NAME: str = "App"
    DEBUG: bool = False
    ACCESS_TOKEN_EXPIRE_DAYS: int = 7

    # CORS Configuration
    CORS_ORIGINS: str  # Comma-separated list of allowed origins, or "*" for all

    # Google OAuth Configuration
    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""
    GOOGLE_REDIRECT_URI: str = ""
    GOOGLE_AUTHORIZATION_URL: str = ""
    GOOGLE_TOKEN_URL: str = ""
    GOOGLE_JWKS_URL: str = ""
    GOOGLE_USERINFO_URL: str = ""
    GOOGLE_OAUTH_SESSION_EXPIRY_SECONDS: str = "3600"

    # Frontend redirect URL after successful login
    FRONTEND_POST_LOGIN_REDIRECT_URL: str = ""

    # Google OAuth callback URL
    GOOGLE_CALLBACK_URL: str = ""

    # Frontend Specific Callback URLs (Hardcoded on backend)
    AGENT_FRONTEND_CALLBACK_URL: str = "http://localhost:3000/google/callback"
    ADMIN_FRONTEND_CALLBACK_URL: str = "http://localhost:3001/google/callback"

    INTERNAL_API_KEY: str = ""

    # database
    DATABASE_URL: str = ""
    JWT_SECRET: str = ""

    # system
    MAX_CONNECTIONS: int = 5
    TIMEOUT_SECONDS: int = 30

    # Pydantic v2 configuration - Use SettingsConfigDict
    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
