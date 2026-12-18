"""Модуль получения ожидания готовности PostgreSQL перед миграциями."""

import asyncio
import logging

from sqlalchemy import text

from secret_santa.config import get_settings
from secret_santa.infrastructure.db.session import create_engine

logger = logging.getLogger(__name__)


async def wait_for_db(attempts: int = 30, delay_seconds: float = 2.0) -> None:
    """Функция получения успешного подключения к PostgreSQL с повторными попытками."""

    settings = get_settings()
    last_error: Exception | None = None
    for attempt in range(1, attempts + 1):
        engine = create_engine(settings.database_url, settings.postgres_ssl)
        try:
            async with engine.connect() as connection:
                await connection.execute(text("SELECT 1"))
            logger.info("PostgreSQL доступен: %s:%s", settings.postgres_host, settings.postgres_port)
            return
        except Exception as error:  # noqa: BLE001
            last_error = error
            logger.warning("Ожидание PostgreSQL, попытка %s/%s: %s", attempt, attempts, error)
            await asyncio.sleep(delay_seconds)
        finally:
            await engine.dispose()
    raise RuntimeError("PostgreSQL недоступен") from last_error


def main() -> None:
    """Функция получения запуска проверки доступности базы данных."""

    logging.basicConfig(level=logging.INFO)
    asyncio.run(wait_for_db())


if __name__ == "__main__":
    main()
