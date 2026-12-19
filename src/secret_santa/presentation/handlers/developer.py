"""Модуль обработчиков команд разработчика."""

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from secret_santa.application.roles import RoleService
from secret_santa.application.services import SecretSantaService
from secret_santa.domain.exceptions import DomainError
from secret_santa.infrastructure.telegram.notifier import TelegramNotifier
from secret_santa.presentation.keyboards import read_confirmation_keyboard
from secret_santa.presentation.texts import recipient_message_text

router = Router(name="developer")


def _confirm_backup_keyboard() -> InlineKeyboardMarkup:
    """Функция сборки кнопок подтверждения бэкапа и очистки пользователей."""

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Да, сохранить бэкап и очистить", callback_data="dev:backup_confirm")],
            [InlineKeyboardButton(text="Отмена", callback_data="dev:backup_cancel")],
        ]
    )


@router.message(Command("backup_users"))
async def backup_users_handler(message: Message) -> None:
    """Функция запроса подтверждения бэкапа и очистки таблицы пользователей."""

    await message.answer(
        "Команда запишет текущую таблицу пользователей в participants_backup через UPSERT "
        "и удалит все записи из основной таблицы participants.\n"
        "Предыдущий бэкап будет затёрт актуальным снимком.\n"
        "Пары жеребьёвки тоже будут очищены, иначе пользователей нельзя удалить из-за связей.\n"
        "Игра вернётся в набор участников.\n\n"
        "Подтвердить?",
        reply_markup=_confirm_backup_keyboard(),
    )


@router.callback_query(F.data == "dev:backup_cancel")
async def backup_cancel_handler(callback: CallbackQuery) -> None:
    """Функция отмены бэкапа и очистки пользователей."""

    await callback.answer("Отменено.")
    if callback.message:
        await callback.message.answer("Очистка таблицы пользователей отменена.")


@router.callback_query(F.data == "dev:backup_confirm")
async def backup_confirm_handler(callback: CallbackQuery, service: SecretSantaService) -> None:
    """Функция выполнения бэкапа и очистки таблицы пользователей."""

    if callback.from_user is None:
        return
    try:
        copied = await service.backup_and_clear_users(callback.from_user.id)
    except DomainError as error:
        await callback.answer(str(error), show_alert=True)
        return
    await callback.answer()
    if callback.message is None:
        return
    if copied == 0:
        await callback.message.answer("Основная таблица пользователей уже пуста. Бэкап не создавался.")
        return
    await callback.message.answer(
        f"Готово. В бэкап скопировано записей: {copied}. Основная таблица пользователей очищена."
    )


@router.callback_query(F.data == "dev:draw_approve")
async def draw_approve_handler(
    callback: CallbackQuery,
    service: SecretSantaService,
    notifier: TelegramNotifier,
) -> None:
    """Функция подтверждения жеребьёвки и рассылки получателей участникам."""

    if callback.from_user is None:
        return
    try:
        results = await service.approve_draw(callback.from_user.id)
    except DomainError as error:
        await callback.answer(str(error), show_alert=True)
        return
    await callback.answer()
    if callback.message:
        await callback.message.edit_reply_markup(reply_markup=None)
        await callback.message.answer("Жеребьёвка подтверждена. Участникам отправлены их получатели.")
    for item in results:
        await notifier.send_text(
            item.giver_telegram_id,
            recipient_message_text(item.recipient),
            reply_markup=read_confirmation_keyboard(),
        )


@router.callback_query(F.data == "dev:draw_reject")
async def draw_reject_handler(
    callback: CallbackQuery,
    service: SecretSantaService,
    notifier: TelegramNotifier,
    roles: RoleService,
) -> None:
    """Функция отклонения жеребьёвки и уведомления только администратора."""

    if callback.from_user is None:
        return
    try:
        await service.reject_draw(callback.from_user.id)
    except DomainError as error:
        await callback.answer(str(error), show_alert=True)
        return
    await callback.answer("Жеребьёвка отклонена.")
    if callback.message:
        await callback.message.edit_reply_markup(reply_markup=None)
    admin_id, _ = roles.staff_telegram_ids()
    await notifier.send_text(
        admin_id,
        "Разработчик отклонил жеребьёвку. Можно заново нажать «Провести жеребьёвку».",
    )
