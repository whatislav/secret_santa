"""Модуль получения отправки сообщений через Telegram Bot API."""

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError
from aiogram.types import InlineKeyboardMarkup


class TelegramNotifier:
    """Класс получения рассылки и персональных уведомлений участникам."""

    def __init__(self, bot: Bot) -> None:
        """Метод получения уведомителя с экземпляром бота."""

        self._bot = bot

    async def send_text(
        self,
        telegram_id: int,
        text: str,
        reply_markup: InlineKeyboardMarkup | None = None,
    ) -> bool:
        """Метод получения результата отправки текстового сообщения."""

        try:
            await self._bot.send_message(
                telegram_id,
                text,
                reply_markup=reply_markup,
                parse_mode="HTML",
            )
            return True
        except TelegramAPIError:
            return False
