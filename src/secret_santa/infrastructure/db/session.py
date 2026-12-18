"""Модуль получения фабрики асинхронных сессий SQLAlchemy."""

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine


def create_engine(database_url: str, use_ssl: bool = False) -> AsyncEngine:
    """Функция получения асинхронного движка PostgreSQL."""

    connect_args = {"ssl": True} if use_ssl else {"ssl": False}
    return create_async_engine(database_url, pool_pre_ping=True, connect_args=connect_args)


def create_session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    """Функция получения фабрики сессий базы данных."""

    return async_sessionmaker(engine, expire_on_commit=False)
