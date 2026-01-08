"""SQLAlchemy base and database session management."""

from datetime import datetime
from typing import AsyncGenerator

from typing import Optional

from sqlalchemy import create_engine, event
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, declared_attr, Session, sessionmaker
from sqlalchemy.pool import NullPool

from src.config import settings

# Check if asyncpg is available for async support
try:
    import asyncpg  # noqa: F401
    ASYNC_SUPPORT = True
except ImportError:
    ASYNC_SUPPORT = False


class Base(DeclarativeBase):
    """Base class for all database models."""
    
    @declared_attr.directive
    def __tablename__(cls) -> str:
        """Generate table name from class name."""
        return cls.__name__.lower().replace("model", "") + "s"
    
    def to_dict(self) -> dict:
        """Convert model instance to dictionary."""
        return {
            column.name: getattr(self, column.name)
            for column in self.__table__.columns
        }


# Create async engine for async operations (if asyncpg is available)
if ASYNC_SUPPORT:
    async_engine = create_async_engine(
        settings.database_url.replace("postgresql://", "postgresql+asyncpg://"),
        poolclass=NullPool,
        echo=settings.log_level == "DEBUG",
        future=True,
    )
    AsyncSessionLocal = async_sessionmaker(
        async_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False,
    )
else:
    async_engine = None
    AsyncSessionLocal = None

# Create sync engine for migrations and sync operations
sync_engine = create_engine(
    settings.database_url,
    pool_size=settings.database_pool_size,
    max_overflow=settings.database_max_overflow,
    echo=settings.log_level == "DEBUG",
    future=True,
)


SessionLocal = sessionmaker(
    sync_engine,
    autocommit=False,
    autoflush=False,
)


async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    """Get async database session.
    
    Yields:
        AsyncSession instance
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


def get_sync_session() -> Session:
    """Get sync database session.
    
    Returns:
        Session instance
    """
    return SessionLocal()


# Note: updated_at is handled by onupdate=datetime.utcnow in column definitions
# No need for event listeners in SQLAlchemy 2.0
