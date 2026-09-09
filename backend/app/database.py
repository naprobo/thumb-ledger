"""
Database connection helpers.

This module creates the async engine, exposes the AsyncSession factory, and
provides the FastAPI database dependency.
"""
from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import get_settings


def _build_async_engine():
    """Build the AsyncEngine lazily so settings are read only when needed."""
    settings = get_settings()
    database_url = settings.database_url
    # Ensure asyncpg is used for runtime database access.
    if database_url.startswith("postgresql://"):
        database_url = database_url.replace("postgresql://", "postgresql+asyncpg://", 1)
    elif database_url.startswith("postgresql+psycopg2://"):
        database_url = database_url.replace("postgresql+psycopg2://", "postgresql+asyncpg://", 1)
    return create_async_engine(
        database_url,
        echo=settings.app_env == "development",
        pool_pre_ping=True,
        pool_size=10,
        max_overflow=20,
    )


# Module-level engine and session factory, both initialized lazily.
_engine = None
_async_session_factory = None


def get_engine():
    """Return the AsyncEngine singleton, initializing it if needed."""
    global _engine
    if _engine is None:
        _engine = _build_async_engine()
    return _engine


def get_session_factory() -> async_sessionmaker[AsyncSession]:
    """Return the AsyncSession factory singleton, initializing it if needed."""
    global _async_session_factory
    if _async_session_factory is None:
        _async_session_factory = async_sessionmaker(
            bind=get_engine(),
            class_=AsyncSession,
            expire_on_commit=False,
            autocommit=False,
            autoflush=False,
        )
    return _async_session_factory


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency that provides a database session.

    Example:
        @router.get("/items")
        async def list_items(db: AsyncSession = Depends(get_db)):
            ...
    """
    session_factory = get_session_factory()
    async with session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
