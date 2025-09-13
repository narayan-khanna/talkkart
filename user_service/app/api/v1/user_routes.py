from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.security import OAuth2PasswordBearer
from app.schemas.user_schema import (
    UserCreateRequest, UserLoginRequest, TokenResponse, UserUpdatePreferencesRequest, UserResponse
)
from app.db.session import get_db
from app.services.user_service import UserService
from app.core.security import decode_access_token
from uuid import UUID

router = APIRouter(tags=["User"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/users/login")

# Dependency to get current user id from JWT
async def get_current_user_id(token: str = Depends(oauth2_scheme)) -> UUID:
    try:
        return decode_access_token(token)
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid token")

# ----------- Signup -----------
@router.post("/signup", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def signup(user: UserCreateRequest, db: AsyncSession = Depends(get_db)):
    service = UserService(db)
    return await service.signup(user)

# ----------- Login -----------
@router.post("/login", response_model=TokenResponse)
async def login(user: UserLoginRequest, db: AsyncSession = Depends(get_db)):
    service = UserService(db)
    return await service.login(user)

# ----------- Update Preferences -----------
@router.put("/preferences", response_model=UserResponse)
async def update_preferences(
    prefs: UserUpdatePreferencesRequest,
    db: AsyncSession = Depends(get_db),
    user_id: UUID = Depends(get_current_user_id)
):
    service = UserService(db)
    return await service.update_preferences(user_id, prefs.preferences)


@router.get("/me", response_model=UserResponse)
async def read_my_profile(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    service = UserService(db)
    return await service.get_profile(user_id)
