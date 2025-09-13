from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.repository.user_repository import UserRepository
from app.core.security import hash_password, verify_password, create_access_token
from app.schemas.user_schema import UserCreateRequest, UserLoginRequest, TokenResponse, UserResponse
from app.core.logging import logger
from uuid import UUID

class UserService:

    def __init__(self, db: AsyncSession):
        self.repo = UserRepository(db)

    async def signup(self, user_data: UserCreateRequest) -> UserResponse:
        existing_user = await self.repo.get_user_by_email(user_data.email)
        if existing_user:
            logger.info("Signup failed: Email already exists", email=user_data.email)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )

        hashed_pwd = hash_password(user_data.password)
        user = await self.repo.create_user(
            name=user_data.name,
            email=user_data.email,
            hashed_password=hashed_pwd
        )
        logger.info("User signed up", user_id=str(user.id))
        return UserResponse.from_orm(user)

    async def login(self, login_data: UserLoginRequest) -> TokenResponse:
        user = await self.repo.get_user_by_email(login_data.email)
        if not user or not verify_password(login_data.password, user.hashed_password):
            logger.warning("Invalid login attempt", email=login_data.email)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )

        access_token = create_access_token(user.id)
        logger.info("Login successful", user_id=str(user.id))
        return TokenResponse(access_token=access_token)

    async def update_preferences(self, user_id, preferences: dict) -> UserResponse:
        user = await self.repo.get_user_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        user.preferences = preferences
        await self.repo.session.commit()
        await self.repo.session.refresh(user)
        logger.info("User preferences updated", user_id=str(user.id))
        return UserResponse.from_orm(user)

    async def get_user_by_id(self, user_id: UUID):
        """
        Returns the ORM user object or None.
        Useful for internal calls where you need the full ORM instance.
        """
        return await self.repo.get_user_by_id(user_id)

    async def get_profile(self, user_id: UUID) -> UserResponse:
        """
        Return public profile fields as UserResponse.
        Raises HTTPException 404 when user not found.
        """
        user = await self.get_user_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        # Map ORM -> schema safely
        return UserResponse.from_orm(user)
