from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models.user import User
from app.core.logging import logger
from uuid import UUID
from typing import Optional

class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_user_by_email(self, email: str) -> Optional[User]:
        try:
            stmt = select(User).where(User.email == email)
            result = await self.session.execute(stmt)
            return result.scalars().first()
        except SQLAlchemyError as e:
            logger.error("DB error while fetching user by email", error=str(e))
            raise

    async def get_user_by_id(self, user_id: UUID) -> Optional[User]:
        try:
            stmt = select(User).where(User.id == user_id)
            result = await self.session.execute(stmt)
            return result.scalars().first()
        except SQLAlchemyError as e:
            logger.error("DB error while fetching user by ID", error=str(e))
            raise

    async def create_user(self, name: str, email: str, hashed_password: str) -> User:
        try:
            new_user = User(name=name, email=email, hashed_password=hashed_password)
            self.session.add(new_user)
            await self.session.commit()
            await self.session.refresh(new_user)
            return new_user
        except SQLAlchemyError as e:
            await self.session.rollback()
            logger.error("DB error while creating user", error=str(e))
            raise
