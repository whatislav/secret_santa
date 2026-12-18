"""Модуль сборки Telegram-бота и диспетчера."""

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from secret_santa.application.roles import RoleService
from secret_santa.application.services import SecretSantaService
from secret_santa.application.unit_of_work import UnitOfWork
from secret_santa.config import Settings
from secret_santa.infrastructure.telegram.notifier import TelegramNotifier
from secret_santa.presentation.filters import DeveloperFilter, StaffFilter
from secret_santa.presentation.handlers import admin, developer, user


def create_bot(settings: Settings) -> Bot:
    """Функция создания экземпляра Telegram-бота."""

    return Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )


def create_dispatcher(
    settings: Settings,
    session_factory: async_sessionmaker[AsyncSession],
    bot: Bot,
) -> Dispatcher:
    """Функция создания диспетчера с прикладными зависимостями."""

    roles = RoleService(settings)
    service = SecretSantaService(lambda: UnitOfWork(session_factory), roles)
    notifier = TelegramNotifier(bot)
    dispatcher = Dispatcher(storage=MemoryStorage())
    dispatcher["service"] = service
    dispatcher["roles"] = roles
    dispatcher["notifier"] = notifier

    developer.router.message.filter(DeveloperFilter(roles))
    developer.router.callback_query.filter(DeveloperFilter(roles))
    admin.router.message.filter(StaffFilter(roles))
    admin.router.callback_query.filter(StaffFilter(roles))
    dispatcher.include_router(developer.router)
    dispatcher.include_router(admin.router)
    dispatcher.include_router(user.router)
    return dispatcher
