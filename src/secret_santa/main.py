"""Модуль получения точки входа Telegram-бота «Тайный Санта»."""

import asyncio
import logging

from secret_santa.config import get_settings
from secret_santa.infrastructure.db.session import create_engine, create_session_factory
from secret_santa.presentation.bot import create_bot, create_dispatcher


async def main() -> None:
    """Функция получения запуска polling Telegram-бота."""

    logging.basicConfig(level=logging.INFO)
    settings = get_settings()
    engine = create_engine(settings.database_url, settings.postgres_ssl)
    session_factory = create_session_factory(engine)
    bot = create_bot(settings)
    dispatcher = create_dispatcher(settings, session_factory, bot)
    await dispatcher.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
