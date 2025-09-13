from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base
from app.core.config import get_settings

settings = get_settings()

# Create async engine
# The `future=True` argument is the default in SQLAlchemy 2.0+ and can be omitted
# if you are on a recent version, but it doesn't hurt to leave it.
engine = create_async_engine(settings.database_url, echo=False, future=True)

# Create async session factory
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# Declarative base class for models
Base = declarative_base()

# Dependency to get DB session per request
async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency that provides a database session for a single request.
    The 'async with' block ensures the session is automatically closed
    after use, even if errors occur.
    """
    async with AsyncSessionLocal() as session:
        yield session
