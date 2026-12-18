"""Модуль получения текстов сообщений бота."""

from secret_santa.application.dto import RecipientCard
from secret_santa.domain.entities import Participant


def welcome_text() -> str:
    """Функция получения приветственного сообщения."""

    return (
        "Привет! Это бот «Тайный Санта».\n\n"
        "Чтобы участвовать, подтвердите участие кнопкой ниже. "
        "Случайный переход в бота в игру не включает."
    )


def developer_welcome_text() -> str:
    """Функция получения приветствия разработчика."""

    return "Вы вошли как разработчик. Админ-панель доступна по команде /admin. В жеребьёвке вы не участвуете."


def ask_full_name_text() -> str:
    """Функция получения запроса обязательного имени и фамилии."""

    return "Укажите имя и фамилию одним сообщением. Например: Анна Иванова."


def ask_gift_wish_text() -> str:
    """Функция получения запроса опционального пожелания к подарку."""

    return (
        "Напишите пожелание к подарку одним сообщением.\n"
        "Если пожелания нет, отправьте «-»."
    )


def participant_menu_text(participant: Participant, drawn: bool) -> str:
    """Функция получения текста пользовательского меню."""

    wish = participant.gift_wish or "не указано"
    status = "Жеребьёвка уже проведена." if drawn else "Жеребьёвка ещё не проведена."
    return (
        f"Вы участвуете как {participant.full_name}.\n"
        f"Пожелание: {wish}\n"
        f"{status}"
    )


def recipient_message_text(card: RecipientCard) -> str:
    """Функция получения сообщения с данными получателя."""

    username = f"@{card.username}" if card.username else "не указан"
    wish = card.gift_wish or "не указано"
    return (
        "Ваш получатель в Тайном Санте:\n\n"
        f"Имя и фамилия: {card.full_name}\n"
        f"Никнейм: {username}\n"
        f"Профиль: <a href=\"{card.profile_url}\">открыть профиль</a>\n"
        f"Пожелание: {wish}"
    )


def format_participant_line(participant: Participant) -> str:
    """Функция получения строки участника для админских списков."""

    username = f"@{participant.username}" if participant.username else "без ника"
    full_name = participant.full_name or "ФИО не указано"
    return f"• {full_name} ({username}, id {participant.telegram_id})"


def admin_panel_text() -> str:
    """Функция получения заголовка админ-панели."""

    return "Админ-панель Тайного Санты. Выберите действие."
