"""Модуль получения конфигурации миграций Alembic."""

import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy.engine import Connection

from secret_santa.config import get_settings
from secret_santa.infrastructure.db.base import Base
from secret_santa.infrastructure.db import models  # noqa: F401
from secret_santa.infrastructure.db.session import create_engine

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Функция получения запуска миграций в offline-режиме."""

    settings = get_settings()
    context.configure(
        url=settings.database_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    """Функция получения выполнения миграций в переданном соединении."""

    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    """Функция получения асинхронного запуска миграций."""

    settings = get_settings()
    connectable = create_engine(settings.database_url, settings.postgres_ssl)
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


def run_migrations_online() -> None:
    """Функция получения запуска миграций в online-режиме."""

    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
