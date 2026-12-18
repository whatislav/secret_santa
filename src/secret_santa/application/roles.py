"""Модуль получения проверки ролей администратора и разработчика."""

from secret_santa.config import Settings


class RoleService:
    """Класс получения ролей пользователя по Telegram ID."""

    def __init__(self, settings: Settings) -> None:
        """Метод получения сервиса ролей из настроек окружения."""

        self._admin_id = settings.admin_telegram_id
        self._developer_id = settings.developer_telegram_id

    def is_admin(self, telegram_id: int) -> bool:
        """Метод получения признака администратора-участника."""

        return telegram_id == self._admin_id

    def is_developer(self, telegram_id: int) -> bool:
        """Метод получения признака разработчика без участия в игре."""

        return telegram_id == self._developer_id

    def is_staff(self, telegram_id: int) -> bool:
        """Метод получения признака доступа к админ-панели."""

        return self.is_admin(telegram_id) or self.is_developer(telegram_id)
