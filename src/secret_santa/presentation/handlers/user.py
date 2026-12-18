"""Модуль получения пользовательских обработчиков Telegram-бота."""

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from secret_santa.application.roles import RoleService
from secret_santa.application.services import SecretSantaService
from secret_santa.domain.entities import GameStatus
from secret_santa.domain.exceptions import DomainError, InvalidFullNameError
from secret_santa.presentation.keyboards import (
    confirm_participation_keyboard,
    gift_wish_keyboard,
    read_confirmation_keyboard,
    user_menu_keyboard,
)
from secret_santa.presentation.states import UserStates
from secret_santa.presentation.texts import (
    ask_full_name_text,
    ask_gift_wish_text,
    developer_welcome_text,
    gift_wish_intro_text,
    invalid_full_name_text,
    participant_menu_text,
    ready_text,
    recipient_message_text,
    skip_participation_text,
    welcome_text,
)

router = Router(name="user")


async def _show_user_menu(message: Message, service: SecretSantaService, telegram_id: int) -> None:
    """Функция получения показа меню участника после заполнения ФИО."""

    participant = await service.get_participant(telegram_id)
    drawn = await service.get_game_status() == GameStatus.DRAWN
    await message.answer(
        participant_menu_text(participant, drawn),
        reply_markup=user_menu_keyboard(drawn),
    )


async def _ask_gift_wish(message: Message) -> None:
    """Функция получения приглашения оставить или пропустить пожелания."""

    await message.answer(gift_wish_intro_text(), reply_markup=gift_wish_keyboard())


async def _finish_registration(message: Message) -> None:
    """Функция получения сообщения о готовности участника к жеребьёвке."""

    await message.answer(ready_text())


@router.message(CommandStart())
async def start_handler(
    message: Message,
    state: FSMContext,
    service: SecretSantaService,
    roles: RoleService,
) -> None:
    """Функция получения обработки команды /start и активации бота."""

    await state.clear()
    user = message.from_user
    if user is None:
        return
    try:
        result = await service.activate_user(
            telegram_id=user.id,
            username=user.username,
            telegram_first_name=user.first_name,
            telegram_last_name=user.last_name,
        )
    except DomainError as error:
        await message.answer(str(error))
        return

    if result.is_developer:
        await message.answer(developer_welcome_text())
        return

    participant = result.participant
    if participant is None:
        return

    if not participant.has_confirmed_participation:
        text = welcome_text()
        if roles.is_admin(user.id):
            text += "\n\nВы администратор. Админ-панель: /admin."
        if not result.registration_open:
            await message.answer("Регистрация уже закрыта.")
            return
        await message.answer(text, reply_markup=confirm_participation_keyboard())
        return

    if not participant.full_name:
        await state.set_state(UserStates.waiting_full_name)
        await message.answer(ask_full_name_text())
        return

    await _show_user_menu(message, service, user.id)


@router.callback_query(F.data == "user:confirm")
async def confirm_participation_handler(
    callback: CallbackQuery,
    state: FSMContext,
    service: SecretSantaService,
) -> None:
    """Функция получения подтверждения участия кнопкой."""

    if callback.from_user is None or callback.message is None:
        return
    try:
        participant = await service.confirm_participation(callback.from_user.id)
    except DomainError as error:
        await callback.answer(str(error), show_alert=True)
        return
    await callback.answer()
    if not participant.full_name:
        await state.set_state(UserStates.waiting_full_name)
        await callback.message.answer(ask_full_name_text())
        return
    await _show_user_menu(callback.message, service, callback.from_user.id)


@router.callback_query(F.data == "user:skip_join")
async def skip_participation_handler(callback: CallbackQuery, state: FSMContext) -> None:
    """Функция получения пропуска участия в игре."""

    await state.clear()
    await callback.answer()
    if callback.message:
        await callback.message.answer(skip_participation_text())


@router.message(UserStates.waiting_full_name)
async def full_name_handler(
    message: Message,
    state: FSMContext,
    service: SecretSantaService,
) -> None:
    """Функция получения обязательного ввода имени и фамилии."""

    if message.from_user is None or not message.text:
        await message.answer(ask_full_name_text())
        return
    try:
        await service.set_full_name(message.from_user.id, message.text)
    except InvalidFullNameError:
        await message.answer(invalid_full_name_text())
        return
    except DomainError as error:
        await message.answer(str(error))
        return
    await state.clear()
    await _ask_gift_wish(message)


@router.callback_query(F.data == "user:wish")
async def wish_button_handler(callback: CallbackQuery, state: FSMContext) -> None:
    """Функция получения запуска ввода пожелания к подарку."""

    if callback.message is None:
        return
    await state.set_state(UserStates.waiting_gift_wish)
    await callback.answer()
    await callback.message.answer(ask_gift_wish_text())


@router.callback_query(F.data == "user:skip_wish")
async def skip_wish_handler(
    callback: CallbackQuery,
    state: FSMContext,
    service: SecretSantaService,
) -> None:
    """Функция получения пропуска пожеланий к подарку."""

    if callback.from_user is None or callback.message is None:
        return
    try:
        participant = await service.get_participant(callback.from_user.id)
        if participant.gift_wish is None:
            await service.set_gift_wish(callback.from_user.id, None)
    except DomainError as error:
        await callback.answer(str(error), show_alert=True)
        return
    await state.clear()
    await callback.answer()
    await _finish_registration(callback.message)


@router.message(UserStates.waiting_gift_wish)
async def gift_wish_handler(
    message: Message,
    state: FSMContext,
    service: SecretSantaService,
) -> None:
    """Функция получения сохранения опционального пожелания к подарку."""

    if message.from_user is None:
        return
    try:
        await service.set_gift_wish(message.from_user.id, message.text)
    except DomainError as error:
        await message.answer(str(error))
        return
    await state.clear()
    await _finish_registration(message)


@router.callback_query(F.data == "user:recipient")
@router.message(Command("recipient"))
async def recipient_handler(
    event: Message | CallbackQuery,
    service: SecretSantaService,
) -> None:
    """Функция получения повторной проверки своего получателя."""

    user = event.from_user
    if user is None:
        return
    target = event.message if isinstance(event, CallbackQuery) else event
    if target is None:
        return
    try:
        card = await service.get_recipient_card(user.id)
    except DomainError as error:
        if isinstance(event, CallbackQuery):
            await event.answer(str(error), show_alert=True)
        else:
            await event.answer(str(error))
        return
    if isinstance(event, CallbackQuery):
        await event.answer()
    await target.answer(
        recipient_message_text(card),
        reply_markup=read_confirmation_keyboard(),
    )


@router.callback_query(F.data == "user:read")
async def read_handler(callback: CallbackQuery, service: SecretSantaService) -> None:
    """Функция получения подтверждения прочтения имени получателя."""

    if callback.from_user is None:
        return
    try:
        await service.mark_assignment_read(callback.from_user.id)
    except DomainError as error:
        await callback.answer(str(error), show_alert=True)
        return
    await callback.answer("Прочтение имени подтверждено.")
    if callback.message:
        await callback.message.answer("Спасибо, прочтение имени сохранено.")
