"""Модуль получения фильтров доступа к админ-панели."""

from aiogram.filters import BaseFilter
from aiogram.types import CallbackQuery, Message, TelegramObject

from secret_santa.application.roles import RoleService


class StaffFilter(BaseFilter):
    """Класс получения фильтра администратора и разработчика."""

    def __init__(self, role_service: RoleService) -> None:
        """Метод получения фильтра с сервисом ролей."""

        self._roles = role_service

    async def __call__(self, event: TelegramObject) -> bool:
        """Метод получения проверки доступа к админским действиям."""

        user = None
        if isinstance(event, Message):
            user = event.from_user
        elif isinstance(event, CallbackQuery):
            user = event.from_user
        return bool(user and self._roles.is_staff(user.id))
