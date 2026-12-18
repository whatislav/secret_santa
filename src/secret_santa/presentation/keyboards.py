"""Модуль получения клавиатур Telegram-бота."""

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from secret_santa.domain.entities import Participant


def confirm_participation_keyboard() -> InlineKeyboardMarkup:
    """Функция получения кнопки подтверждения участия."""

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Подтвердить участие", callback_data="user:confirm")]
        ]
    )


def user_menu_keyboard(drawn: bool) -> InlineKeyboardMarkup:
    """Функция получения меню участника."""

    rows = [
        [InlineKeyboardButton(text="Моё пожелание", callback_data="user:wish")],
    ]
    if drawn:
        rows.append([InlineKeyboardButton(text="Мой получатель", callback_data="user:recipient")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def read_confirmation_keyboard() -> InlineKeyboardMarkup:
    """Функция получения кнопки подтверждения прочтения имени."""

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Я прочитал имя", callback_data="user:read")]
        ]
    )


def admin_panel_keyboard(is_admin_participant: bool, drawn: bool) -> InlineKeyboardMarkup:
    """Функция получения кнопок админ-панели."""

    rows = [
        [InlineKeyboardButton(text="Кто активировал бота", callback_data="admin:activated")],
        [InlineKeyboardButton(text="Кто подтвердил участие", callback_data="admin:confirmed")],
        [InlineKeyboardButton(text="Провести жеребьёвку", callback_data="admin:draw")],
        [InlineKeyboardButton(text="Показать пары", callback_data="admin:pairs")],
        [InlineKeyboardButton(text="Разослать сообщение", callback_data="admin:broadcast")],
        [InlineKeyboardButton(text="Кто прочитал имя", callback_data="admin:reads")],
        [InlineKeyboardButton(text="Пожелания участников", callback_data="admin:wishes")],
        [InlineKeyboardButton(text="Изменить ФИО", callback_data="admin:edit_name")],
    ]
    if drawn and is_admin_participant:
        rows.insert(4, [InlineKeyboardButton(text="Показать мою пару", callback_data="admin:my_pair")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def participants_choice_keyboard(participants: list[Participant]) -> InlineKeyboardMarkup:
    """Функция получения кнопок выбора участника для правки ФИО."""

    rows = [
        [
            InlineKeyboardButton(
                text=participant.display_name[:60],
                callback_data=f"admin:edit:{participant.id}",
            )
        ]
        for participant in participants
        if participant.id is not None
    ]
    rows.append([InlineKeyboardButton(text="Назад", callback_data="admin:panel")])
    return InlineKeyboardMarkup(inline_keyboard=rows)
