from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import RedirectResponse, JSONResponse
from starlette.responses import Response
from sqlalchemy.orm import Session
from urllib.parse import urlencode
from datetime import datetime
from typing import Optional
import uuid
import httpx
import logging

from app.core.config import get_settings
from app.core.database import get_db
from app.core.security import (
    create_access_token,
    verify_password,
    hash_password,
    get_current_user_from_token,
)
from app.modules.auth.schema import (
    LoginResponse,
    LoginRequest,
    UserLoginSchema,
    GoogleAuthURLResponse,
    UserInfo,
    ModuleInfo,
    AccessControl,
    AuthInfo,
)
from app.modules.users.schema import GoogleUserCreate, UserResponse
from app.modules.users.repository import UserRepository
from app.modules.users.model import User
from app.modules.roles.repository import RoleRepository
from app.modules.roles.model import Role
from app.modules.roles.schema import RoleName
from app.modules.modules.model import Module
from app.modules.permissions.model import Permission, PermissionKey, RolePermission

settings = get_settings()
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["Authentication"])

# Google OAuth Configuration
GOOGLE_AUTH_BASE_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USER_INFO_URL = "https://www.googleapis.com/oauth2/v2/userinfo"


@router.get("/google", response_model=GoogleAuthURLResponse)
def get_google_auth_url(app: Optional[str] = "agent"):
    """
    Generate Google OAuth URL for sign-in.
    Redirect users to this URL to authenticate with Google.
    - app: The frontend application identifier ('agent' or 'admin')
    """
    params = {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "redirect_uri": settings.GOOGLE_REDIRECT_URI,
        "response_type": "code",
        "scope": "openid email profile",
        "access_type": "offline",
        "prompt": "consent",
        "state": app
        or "agent",  # Use 'app' as the state to remember which frontend called
    }

    auth_url = f"{GOOGLE_AUTH_BASE_URL}?{urlencode(params)}"

    return GoogleAuthURLResponse(
        auth_url=auth_url, redirect_uri=settings.GOOGLE_REDIRECT_URI
    )


@router.get("/google/callback")
async def google_oauth_callback(
    code: str,
    request: Request,
    state: Optional[str] = None,
    db: Session = Depends(get_db),
):
    """
    Handle Google OAuth callback.
    Exchange code for token, create/login user, and redirect to frontend with token.
    """
    logger.info("Google callbacke is being invoked")

    try:
        # 1. Exchange authorization code for access token
        token_data = {
            "code": code,
            "client_id": settings.GOOGLE_CLIENT_ID,
            "client_secret": settings.GOOGLE_CLIENT_SECRET,
            "redirect_uri": settings.GOOGLE_REDIRECT_URI,
            "grant_type": "authorization_code",
        }

        logger.info(
            f"Exchanging code for token with redirect_uri: {settings.GOOGLE_REDIRECT_URI}"
        )

        async with httpx.AsyncClient() as client:
            token_response = await client.post(GOOGLE_TOKEN_URL, data=token_data)
            token_result = token_response.json()

            logger.info(f"Token response status: {token_response.status_code}")

            if "error" in token_result:
                logger.error(f"Google token error: {token_result}")
                error_msg = token_result.get(
                    "error_description", token_result.get("error", "Unknown error")
                )
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Google OAuth error: {error_msg}",
                )

            access_token = token_result.get("access_token")
            logger.info("Successfully obtained access token from Google")

            # 2. Get user info from Google
            user_info_response = await client.get(
                GOOGLE_USER_INFO_URL,
                headers={"Authorization": f"Bearer {access_token}"},
            )
            google_user_info = user_info_response.json()

            logger.info(f"Google user info received: {google_user_info.get('email')}")

    except httpx.RequestError as e:
        logger.error(f"HTTP request error during Google OAuth: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Failed to communicate with Google OAuth service",
        )
    except Exception as e:
        logger.error(f"Unexpected error during Google OAuth: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to authenticate with Google: {str(e)}",
        )

    # 3. Process user (create or update)
    try:
        user_repo = UserRepository(db)
        role_repo = RoleRepository(db)

        email = google_user_info.get("email")
        if not email:
            logger.error("No email received from Google")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email not provided by Google",
            )

        user = user_repo.get_by_email(email)
        logger.info(f"User lookup by email {email}: {'found' if user else 'not found'}")

        if not user:
            # Get default role
            default_role = role_repo.get_by_name(RoleName.CANDIDATE)
            if not default_role:
                logger.error("Default role 'CANDIDATE' not found in database")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Default user role not configured",
                )

            google_user_data = GoogleUserCreate(
                email=email,
                external_id=google_user_info.get("id"),
                first_name=google_user_info.get("given_name", ""),
                last_name=google_user_info.get("family_name", ""),
                role_id=default_role.role_id,
            )

            user = user_repo.create_google_user(google_user_data)
            logger.info(f"Created new Google user: {user.email} (ID: {user.user_id})")
        else:
            logger.info(
                f"Existing user logged in with Google: {user.email} (ID: {user.user_id})"
            )

        # 4. Update last login timestamp
        user.last_login_at = datetime.now()
        db.commit()
        logger.info("Updated last login timestamp")

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing user: {e}", exc_info=True)
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process user data",
        )

    # 5. Generate JWT token
    try:
        # Ensure user_id is valid
        if not user.user_id:
            raise ValueError("User ID is missing")
        user_role = role_repo.get_by_id(user.role_id)
        if not user_role:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="User role not found",
            )

        # jwt_token = create_access_token(data={"sub": str(user.user_id)})
        jwt_token = create_access_token(
            data={
                "sub": str(user.user_id),
                "role": user_role.role_name,
                "role_id": str(user.role_id),
            }
        )
        logger.info(f"JWT token generated successfully for user: {user.user_id}")

        # Verify token can be decoded (optional but helpful for debugging)
        # from app.core.security import decode_token
        # decoded = decode_token(jwt_token)
        # logger.info(f"Token verification: {decoded}")

    except Exception as e:
        logger.error(f"Token generation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate authentication token",
        )

    # 6. Build login response with proper structure
    try:
        login_response = _build_login_response(user, db, jwt_token)
        logger.info("Built login response with proper structure")
    except Exception as e:
        logger.error(f"Error building login response: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to build login response",
        )

    # 7. Create redirect response with token in URL query parameter
    # Frontend callback page will extract the token and store in localStorage
    try:
        # Map state (app identifier) to hardcoded frontend URLs
        frontend_url_map = {
            "agent": settings.AGENT_FRONTEND_CALLBACK_URL,
            "admin": settings.ADMIN_FRONTEND_CALLBACK_URL,
        }

        callback_url = frontend_url_map.get(state, settings.AGENT_FRONTEND_CALLBACK_URL)

        logger.info(f"App identifier: {state}, Redirecting to: {callback_url}")

        # Determine connector (? or &)
        connector = "&" if "?" in callback_url else "?"
        redirect_url = f"{callback_url}{connector}token={jwt_token}"

        redirect_response = RedirectResponse(
            url=redirect_url,
            status_code=302,
        )

        return redirect_response

    except Exception as e:
        logger.error(f"Error creating response: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to complete authentication",
        )


@router.post("/login")
def login_with_email_password(
    login_data: UserLoginSchema,
    db: Session = Depends(get_db),
):
    """
    Authenticate user with email and password.
    Returns comprehensive login response with user info, permissions, and access token.
    """
    # 1. Verify User
    user_repo = UserRepository(db)
    user = user_repo.get_by_email(login_data.email)
    if not user:
        raise HTTPException(status_code=404, detail="User is not found")
    role_repo = RoleRepository(db)
    role = role_repo.get_by_id(user.role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")

    if not user or not user.password_hash:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials"
        )

    if not verify_password(login_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials"
        )

    if not user.is_active or user.is_deleted:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Account is disabled"
        )

    # Update last login
    user.last_login_at = datetime.now()
    db.commit()

    # Generate JWT token with role info for consistency
    jwt_token = create_access_token(
        data={
            "sub": str(user.user_id),
            # "role": user.role.role_name if user.role else "candidate",
            "role": role.role_name,
            "role_id": str(user.role_id) if user.role_id else None,
        }
    )

    # Build login response
    login_response = _build_login_response(user, db, jwt_token)

    # Create JSON response with structured data (token is already in the response)
    # Frontend will store the token in localStorage
    response = Response(
        content=login_response.model_dump_json(), media_type="application/json"
    )

    return response


def _build_login_response(user: User, db: Session, access_token: str) -> LoginResponse:
    """
    Build comprehensive login response with user info, access control, and auth token.

    Args:
        user: Authenticated user
        db: Database session

    Returns:
        LoginResponse with complete user data and permissions
    """
    # Get user role
    role_repo = RoleRepository(db)
    user_role = role_repo.get_by_id(user.role_id)

    if not user_role:
        # Default to CANDIDATE role if user has no role
        user_role = role_repo.get_by_name(RoleName.CANDIDATE)

    # 2. Fetch Modules linked to User's Role
    # Joins: Role -> RolePermissions -> Permissions -> Modules
    modules_query = (
        db.query(Module)
        .join(Permission, Permission.module_id == Module.module_id)
        .join(RolePermission, RolePermission.permission_id == Permission.permission_id)
        .filter(RolePermission.role_id == user.role_id)
        .filter(Module.is_active == True)
        .distinct()
        .order_by(Module.sort_order)
    )

    modules_raw = modules_query.all()

    # 3. Fetch Permission Keys
    # Joins: Role -> RolePermissions -> Permissions -> PermissionKeys
    permissions_query = (
        db.query(PermissionKey.key_name)
        .join(
            Permission, Permission.permission_key_id == PermissionKey.permission_key_id
        )
        .join(RolePermission, RolePermission.permission_id == Permission.permission_id)
        .filter(RolePermission.role_id == user.role_id)
        .filter(Permission.is_active == True)
    )

    permissions_raw = permissions_query.all()
    permission_list = [p.key_name for p in permissions_raw]

    # 5. Construct comprehensive response
    login_response = LoginResponse(
        # user=UserInfo(
        #     user_id=user.user_id,
        #     email=user.email,
        #     full_name=f"{user.first_name} {user.last_name}",
        #     role={
        #         "role_id": str(user.role_id),
        #         "name": user_role.role_name if user_role.role_name else "Unknown",
        #     },
        #     org_unit_id=user.org_unit_id,
        #     mfa_enabled=user.mfa_enabled,
        # ),
        user=UserInfo(
            user_id=user.user_id,
            email=user.email,
            full_name=f"{user.first_name} {user.last_name}",
            role={
                "role_id": str(user.role_id) if user.role_id else None,
                "name": user_role.role_name if user_role else "candidate",
            },
            org_unit_id=user.org_unit_id,
            mfa_enabled=user.mfa_enabled,
        ),
        access_control=AccessControl(
            modules=[
                ModuleInfo(
                    id=module.module_id,
                    key=module.module_key,
                    name=module.display_name,
                    icon=module.icon_name,
                    order=module.sort_order,
                )
                for module in modules_raw
            ],
            permissions=permission_list,
        ),
        access_token=access_token,
    )

    return login_response


@router.post("/logout")
def logout():
    """
    Logout user. Frontend should clear the token from localStorage.
    """
    return {"message": "Successfully logged out"}


@router.get("/me", response_model=LoginResponse)
def get_current_user_info(
    current_user: User = Depends(get_current_user_from_token),
    db: Session = Depends(get_db),
):
    """
    Get current authenticated user information.
    Returns comprehensive user info, role details, and access control (modules & permissions).
    """
    # Get user role
    role_repo = RoleRepository(db)
    user_role = role_repo.get_by_id(current_user.role_id)

    if not user_role:
        # Default to CANDIDATE role if user has no role
        user_role = role_repo.get_by_name(RoleName.CANDIDATE)

    # Fetch Modules linked to User's Role
    modules_query = (
        db.query(Module)
        .join(Permission, Permission.module_id == Module.module_id)
        .join(RolePermission, RolePermission.permission_id == Permission.permission_id)
        .filter(RolePermission.role_id == current_user.role_id)
        .filter(Module.is_active == True)
        .distinct()
        .order_by(Module.sort_order)
    )

    modules_raw = modules_query.all()

    # Fetch Permission Keys
    permissions_query = (
        db.query(PermissionKey.key_name)
        .join(
            Permission, Permission.permission_key_id == PermissionKey.permission_key_id
        )
        .join(RolePermission, RolePermission.permission_id == Permission.permission_id)
        .filter(RolePermission.role_id == current_user.role_id)
        .filter(Permission.is_active == True)
    )

    permissions_raw = permissions_query.all()
    permission_list = [p.key_name for p in permissions_raw]

    # Construct response matching the desired format
    return LoginResponse(
        user=UserInfo(
            user_id=current_user.user_id,
            email=current_user.email,
            full_name=f"{current_user.first_name} {current_user.last_name}",
            role={
                "role_id": str(current_user.role_id) if current_user.role_id else None,
                "name": user_role.role_name if user_role else "candidate",
            },
            org_unit_id=current_user.org_unit_id,
            mfa_enabled=current_user.mfa_enabled,
        ),
        access_control=AccessControl(
            modules=[
                ModuleInfo(
                    id=module.module_id,
                    key=module.module_key,
                    name=module.display_name,
                    icon=module.icon_name,
                    order=module.sort_order,
                )
                for module in modules_raw
            ],
            permissions=permission_list,
        ),
        access_token=None,
    )
