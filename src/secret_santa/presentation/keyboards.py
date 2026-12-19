"""Модуль клавиатур Telegram-бота."""

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from secret_santa.domain.entities import Participant


def confirm_participation_keyboard() -> InlineKeyboardMarkup:
    """Функция сборки кнопок подтверждения или пропуска участия."""

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🎅 Да, готов творить чудеса!", callback_data="user:confirm")],
            [InlineKeyboardButton(text="☃️ В этот раз пропущу", callback_data="user:skip_join")],
        ]
    )


def gift_wish_keyboard() -> InlineKeyboardMarkup:
    """Функция сборки кнопок ввода или пропуска пожеланий."""

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="💌 Оставить пожелания", callback_data="user:wish")],
            [InlineKeyboardButton(text="🎁 Пропустить — люблю сюрпризы!", callback_data="user:skip_wish")],
        ]
    )


def user_menu_keyboard(drawn: bool) -> InlineKeyboardMarkup:
    """Функция сборки меню участника."""

    rows = [
        [InlineKeyboardButton(text="💌 Оставить пожелания", callback_data="user:wish")],
    ]
    if drawn:
        rows.append([InlineKeyboardButton(text="🎁 Моя тайная миссия", callback_data="user:recipient")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def read_confirmation_keyboard() -> InlineKeyboardMarkup:
    """Функция сборки кнопки подтверждения прочтения имени."""

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Я прочитал имя", callback_data="user:read")]
        ]
    )


def draw_approval_keyboard() -> InlineKeyboardMarkup:
    """Функция сборки кнопок подтверждения или отклонения жеребьёвки."""

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Подтвердить жеребьёвку", callback_data="dev:draw_approve")],
            [InlineKeyboardButton(text="Отклонить жеребьёвку", callback_data="dev:draw_reject")],
        ]
    )


def admin_panel_keyboard(
    is_admin_participant: bool,
    drawn: bool,
    can_draw: bool,
    can_edit_names: bool,
) -> InlineKeyboardMarkup:
    """Функция сборки кнопок админ-панели."""

    rows = [
        [InlineKeyboardButton(text="Кто активировал бота", callback_data="admin:activated")],
        [InlineKeyboardButton(text="Кто подтвердил участие", callback_data="admin:confirmed")],
    ]
    if can_draw:
        rows.append([InlineKeyboardButton(text="Провести жеребьёвку", callback_data="admin:draw")])
    if drawn:
        rows.append([InlineKeyboardButton(text="Показать пары", callback_data="admin:pairs")])
        if is_admin_participant:
            rows.append([InlineKeyboardButton(text="Показать мою пару", callback_data="admin:my_pair")])
    rows.extend(
        [
            [InlineKeyboardButton(text="Разослать сообщение", callback_data="admin:broadcast")],
            [InlineKeyboardButton(text="Кто прочитал имя", callback_data="admin:reads")],
            [InlineKeyboardButton(text="Пожелания участников", callback_data="admin:wishes")],
        ]
    )
    if can_edit_names:
        rows.append([InlineKeyboardButton(text="Изменить ФИО", callback_data="admin:edit_name")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def participants_choice_keyboard(participants: list[Participant]) -> InlineKeyboardMarkup:
    """Функция сборки кнопок выбора участника для правки ФИО."""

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
