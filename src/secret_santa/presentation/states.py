"""Модуль получения состояний FSM для диалогов бота."""

from aiogram.fsm.state import State, StatesGroup


class UserStates(StatesGroup):
    """Класс получения состояний пользовательского сценария."""

    waiting_full_name = State()
    waiting_gift_wish = State()


class AdminStates(StatesGroup):
    """Класс получения состояний админ-панели."""

    waiting_broadcast = State()
    waiting_participant_full_name = State()
