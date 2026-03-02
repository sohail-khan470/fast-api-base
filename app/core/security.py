from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from jose import jwt, ExpiredSignatureError, JWTError
from fastapi import Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
import bcrypt
import secrets
import base64
import logging

from app.core.config import get_settings
from app.core.database import get_db

settings = get_settings()
logger = logging.getLogger(__name__)

# JWT Configuration
SECRET_KEY = settings.JWT_SECRET
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_DAYS = getattr(settings, "ACCESS_TOKEN_EXPIRE_DAYS", 7)


def hash_password(password: str) -> str:
    """
    Hash a password using bcrypt.

    Args:
        password: Plain text password to hash

    Returns:
        str: Hashed password
    """
    # Ensure password is properly encoded and not too long
    password_bytes = password.encode("utf-8")
    if len(password_bytes) > 72:
        password_bytes = password_bytes[:72]

    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password_bytes, salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against its hash.

    Args:
        plain_password: Plain text password to verify
        hashed_password: Hashed password to check against

    Returns:
        bool: True if password is correct, False otherwise
    """
    try:
        # Ensure password is properly encoded and not too long
        password_bytes = plain_password.encode("utf-8")
        if len(password_bytes) > 72:
            password_bytes = password_bytes[:72]

        return bcrypt.checkpw(password_bytes, hashed_password.encode("utf-8"))
    except Exception:
        return False


def create_access_token(
    data: Dict[str, Any], expires_delta: Optional[timedelta] = None
) -> str:
    """
    Create a JWT access token.

    Args:
        data: Data to encode in the token
        expires_delta: Optional custom expiration time

    Returns:
        str: Encoded JWT token
    """
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(days=ACCESS_TOKEN_EXPIRE_DAYS)

    to_encode.update({"exp": expire})
    to_encode.update({"iat": datetime.utcnow()})

    try:
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt
    except Exception as e:
        logger.error(f"Error creating access token: {e}")
        raise


def create_refresh_token(data: Dict[str, Any]) -> str:
    """
    Create a JWT refresh token with longer expiration.

    Args:
        data: Data to encode in the token

    Returns:
        str: Encoded JWT refresh token
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=30)  # Refresh tokens last 30 days

    to_encode.update({"exp": expire})
    to_encode.update({"iat": datetime.utcnow()})
    to_encode.update({"type": "refresh"})

    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def verify_token(token: str) -> Dict[str, Any]:
    """
    Verify and decode a JWT token.

    Args:
        token: The JWT token to verify

    Returns:
        dict: The decoded token payload

    Raises:
        ExpiredSignatureError: If the token has expired
        JWTError: If the token is invalid
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except ExpiredSignatureError:
        logger.warning("Token has expired")
        raise ExpiredSignatureError("Token has expired")
    except JWTError as e:
        logger.warning(f"Invalid token: {str(e)}")
        raise JWTError(f"Invalid token: {str(e)}")


def get_current_user_from_token(
    request: Request,
    db: Session = Depends(get_db),
):
    """
    Extract current user from JWT access token in Authorization header.

    Args:
        request: FastAPI Request object to access headers
        db: Database session

    Returns:
        User model instance

    Raises:
        HTTPException: If token is missing, invalid, or user not found
    """
    try:
        # Try to get token from Authorization header first
        auth_header = request.headers.get("Authorization")
        token = None

        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header[7:]  # Get token after "Bearer "

        if not token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Not authenticated. Please log in.",
            )

        payload = verify_token(token)
        user_id: str = payload.get("sub")

        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
            )

        # Import here to avoid circular imports
        from app.modules.users.repository import UserRepository

        user_repo = UserRepository(db)
        user = user_repo.get_by_id(user_id)

        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
            )

        return user

    except ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
        )
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
        )


def generate_secure_token() -> str:
    """
    Generate a cryptographically secure random token.

    Returns:
        str: Base64 encoded secure token
    """
    return base64.urlsafe_b64encode(secrets.token_bytes(32)).decode("ascii")


def verify_admin_role(current_user):
    """
    Verify that the current user has admin role.

    Args:
        current_user: Current authenticated user

    Raises:
        HTTPException: If user is not admin
    """
    # Import here to avoid circular imports
    from app.modules.roles.model import RoleName
    from app.modules.roles.repository import RoleRepository
    from app.core.database import SessionLocal

    with SessionLocal() as db:
        role_repo = RoleRepository(db)
        user_role = role_repo.get_by_id(current_user.role_id)

        if not user_role or user_role.name != RoleName.ADMIN:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions"
            )


def verify_api_key(request: Request) -> str:
    """
    Extract and verify API key from request headers.
    Checks for 'API-Key' header (case-insensitive).

    Args:
        request: FastAPI Request object

    Returns:
        API key string if found and valid

    Raises:
        HTTPException 401: If API key is missing or invalid
    """
    # Check for API-Key header (case-insensitive)
    api_key = request.headers.get("api-key") or request.headers.get("API-Key")

    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing API key. Please provide API key in 'API-Key' header",
            headers={"WWW-Authenticate": "ApiKey"},
        )

    # Verify against configured API key
    expected_key = settings.INTERNAL_API_KEY
    if not expected_key:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="API key authentication not configured on server",
        )

    # Use secrets.compare_digest for constant-time comparison (prevents timing attacks)
    if not secrets.compare_digest(api_key, expected_key):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API-Key",
            headers={"WWW-Authenticate": "ApiKey"},
        )

    return api_key
