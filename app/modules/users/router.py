from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.params import Body
from sqlalchemy.orm import Session
from app.modules.users.schema import UserCreate, UserResponse, GoogleUserCreate, UserContactUpdate, UserInfoResponse
from app.modules.users.model import User
from app.core.database import get_db
from app.modules.users.service import UserService
from app.core.security import verify_api_key
from uuid import UUID
import logging

# Set up logger
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/", response_model=UserResponse)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    service = UserService(db)
    return service.create_user(user)


@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: UUID, db: Session = Depends(get_db)):
    service = UserService(db)
    user = service.get_user(user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


# Google Sign-in endpoint
@router.post("/google", response_model=UserResponse)
def google_signin(google_user: GoogleUserCreate, db: Session = Depends(get_db)):
    """Handle Google sign-in - creates or links user account"""
    service = UserService(db)
    return service.google_signin(google_user)

