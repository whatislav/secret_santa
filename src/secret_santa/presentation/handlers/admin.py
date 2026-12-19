"""Модуль обработчиков админ-панели Telegram-бота."""

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from secret_santa.application.dto import PairView
from secret_santa.application.roles import RoleService
from secret_santa.application.services import SecretSantaService
from secret_santa.domain.entities import GameStatus
from secret_santa.domain.exceptions import DomainError, DrawPendingApprovalError, InvalidFullNameError
from secret_santa.infrastructure.telegram.notifier import TelegramNotifier
from secret_santa.presentation.keyboards import (
    admin_panel_keyboard,
    draw_approval_keyboard,
    participants_choice_keyboard,
)
from secret_santa.presentation.states import AdminStates
from secret_santa.presentation.texts import (
    admin_panel_text,
    format_participant_line,
)

router = Router(name="admin")


async def _send_admin_panel(message: Message, service: SecretSantaService, roles: RoleService, telegram_id: int) -> None:
    """Функция отправки админ-панели."""

    status = await service.get_game_status()
    drawn = status == GameStatus.DRAWN
    is_admin = roles.is_admin(telegram_id)
    can_draw = is_admin and status != GameStatus.DRAWN
    can_edit_names = status == GameStatus.REGISTRATION
    await message.answer(
        admin_panel_text(status),
        reply_markup=admin_panel_keyboard(is_admin, drawn, can_draw, can_edit_names),
    )


@router.message(Command("admin"))
async def admin_command_handler(
    message: Message,
    service: SecretSantaService,
    roles: RoleService,
) -> None:
    """Функция открытия админ-панели командой /admin."""

    if message.from_user is None:
        return
    await _send_admin_panel(message, service, roles, message.from_user.id)


@router.callback_query(F.data == "admin:panel")
async def admin_panel_handler(
    callback: CallbackQuery,
    service: SecretSantaService,
    roles: RoleService,
) -> None:
    """Функция возврата в админ-панель."""

    if callback.from_user is None or callback.message is None:
        return
    await callback.answer()
    await _send_admin_panel(callback.message, service, roles, callback.from_user.id)


@router.callback_query(F.data == "admin:activated")
async def activated_list_handler(callback: CallbackQuery, service: SecretSantaService) -> None:
    """Функция показа списка активировавших бота пользователей."""

    if callback.message is None:
        return
    people = await service.list_activated()
    text = (
        "Пока никто не активировал бота. Количество: 0."
        if not people
        else f"Активировали бота ({len(people)}):\n" + "\n".join(
            format_participant_line(person) for person in people
        )
    )
    await callback.answer()
    await callback.message.answer(text)


@router.callback_query(F.data == "admin:confirmed")
async def confirmed_list_handler(callback: CallbackQuery, service: SecretSantaService) -> None:
    """Функция показа списка подтвердивших участие пользователей."""

    if callback.message is None:
        return
    people = await service.list_confirmed()
    text = (
        "Пока никто не подтвердил участие. Количество: 0."
        if not people
        else f"Подтвердили участие ({len(people)}):\n" + "\n".join(
            format_participant_line(person) for person in people
        )
    )
    await callback.answer()
    await callback.message.answer(text)


@router.callback_query(F.data == "admin:reads")
async def reads_list_handler(callback: CallbackQuery, service: SecretSantaService) -> None:
    """Функция показа списка подтвердивших прочтение имени."""

    if callback.message is None:
        return
    people = await service.list_read_confirmations()
    text = "Пока никто не подтвердил прочтение." if not people else "Прочитали имя:\n" + "\n".join(
        format_participant_line(person) for person in people
    )
    await callback.answer()
    await callback.message.answer(text)


@router.callback_query(F.data == "admin:wishes")
async def wishes_list_handler(callback: CallbackQuery, service: SecretSantaService) -> None:
    """Функция показа списка пожеланий участников."""

    if callback.message is None:
        return
    people = await service.list_wishes()
    if not people:
        text = "Подтвердивших участие пока нет."
    else:
        lines = []
        for person in people:
            wish = person.gift_wish or "не указано"
            lines.append(f"{format_participant_line(person)}\n  Пожелание: {wish}")
        text = "Пожелания участников:\n" + "\n".join(lines)
    await callback.answer()
    await callback.message.answer(text)


async def _send_pairs_to_developer(
    notifier: TelegramNotifier,
    roles: RoleService,
    pairs: list[PairView],
) -> bool:
    """Функция отправки пар разработчику для подтверждения или отклонения."""

    pairs_text = "Пары для проверки:\n" + "\n".join(
        f"• {pair.giver.display_name} → {pair.receiver.display_name}" for pair in pairs
    )
    _, developer_id = roles.staff_telegram_ids()
    return await notifier.send_text(
        developer_id,
        pairs_text,
        reply_markup=draw_approval_keyboard(),
    )


@router.callback_query(F.data == "admin:draw")
async def draw_handler(
    callback: CallbackQuery,
    service: SecretSantaService,
    notifier: TelegramNotifier,
    roles: RoleService,
) -> None:
    """Функция запуска распределения и отправки пар разработчику."""

    if callback.from_user is None or callback.message is None:
        return
    if not roles.is_admin(callback.from_user.id):
        await callback.answer("Запустить распределение может только администратор.", show_alert=True)
        return
    try:
        proposal = await service.propose_draw(callback.from_user.id)
        notice = "Жеребьёвка проведена и отправлена разработчику на подтверждение."
    except DrawPendingApprovalError:
        proposal = await service.get_pending_proposal()
        notice = "Пары повторно отправлены разработчику на подтверждение."
    except DomainError as error:
        await callback.answer(str(error), show_alert=True)
        return
    await callback.answer()
    await callback.message.answer(notice)
    delivered = await _send_pairs_to_developer(notifier, roles, proposal.pairs)
    if not delivered:
        await callback.message.answer("Не удалось отправить пары разработчику. Проверьте, что он запускал бота.")


@router.callback_query(F.data == "admin:pairs")
async def pairs_handler(
    callback: CallbackQuery,
    service: SecretSantaService,
    roles: RoleService,
) -> None:
    """Функция показа списка пар без пары администратора при первом просмотре."""

    if callback.from_user is None or callback.message is None:
        return
    try:
        pairs = await service.list_pairs(callback.from_user.id, include_admin_pair=False)
    except DomainError as error:
        await callback.answer(str(error), show_alert=True)
        return
    if not pairs:
        text = "Пар для показа нет."
    else:
        text = "Пары тайного санты:\n" + "\n".join(
            f"• {pair.giver.display_name} → {pair.receiver.display_name}" for pair in pairs
        )
    if roles.is_admin(callback.from_user.id):
        text += "\n\nПара администратора скрыта. Откройте её кнопкой «Показать мою пару»."
    await callback.answer()
    await callback.message.answer(text)


@router.callback_query(F.data == "admin:my_pair")
async def admin_pair_handler(
    callback: CallbackQuery,
    service: SecretSantaService,
    roles: RoleService,
) -> None:
    """Функция отдельного показа пары администратора."""

    if callback.from_user is None or callback.message is None:
        return
    if not roles.is_admin(callback.from_user.id):
        await callback.answer("Эта кнопка доступна только администратору.", show_alert=True)
        return
    try:
        pair = await service.get_admin_pair()
    except DomainError as error:
        await callback.answer(str(error), show_alert=True)
        return
    await callback.answer()
    await callback.message.answer(
        f"Пара администратора:\n• {pair.giver.display_name} → {pair.receiver.display_name}"
    )


@router.callback_query(F.data == "admin:broadcast")
async def broadcast_start_handler(callback: CallbackQuery, state: FSMContext) -> None:
    """Функция запуска текстовой рассылки."""

    if callback.message is None:
        return
    await state.set_state(AdminStates.waiting_broadcast)
    await callback.answer()
    await callback.message.answer("Введите текст рассылки одним сообщением.")


@router.message(AdminStates.waiting_broadcast)
async def broadcast_text_handler(
    message: Message,
    state: FSMContext,
    service: SecretSantaService,
    notifier: TelegramNotifier,
    roles: RoleService,
) -> None:
    """Функция отправки текстовой рассылки участникам."""

    if not message.text:
        await message.answer("Нужен текст сообщения.")
        return
    recipients = await service.list_broadcast_recipients()
    recipient_ids = {person.telegram_id for person in recipients}
    recipient_ids.update(roles.staff_telegram_ids())
    sent = 0
    for telegram_id in recipient_ids:
        if await notifier.send_text(telegram_id, message.text):
            sent += 1
    await state.clear()
    await message.answer(f"Рассылка завершена. Доставлено: {sent} из {len(recipient_ids)}.")


@router.callback_query(F.data == "admin:edit_name")
async def edit_name_start_handler(callback: CallbackQuery, service: SecretSantaService) -> None:
    """Функция выбора пользователя для правки ФИО."""

    if callback.message is None:
        return
    if await service.get_game_status() != GameStatus.REGISTRATION:
        await callback.answer("Список участников уже зафиксирован.", show_alert=True)
        return
    people = await service.list_activated()
    await callback.answer()
    if not people:
        await callback.message.answer("Пока нет пользователей для правки.")
        return
    await callback.message.answer(
        "Выберите пользователя, которому нужно указать имя и фамилию.",
        reply_markup=participants_choice_keyboard(people),
    )


@router.callback_query(F.data.startswith("admin:edit:"))
async def edit_name_choose_handler(callback: CallbackQuery, state: FSMContext) -> None:
    """Функция выбора конкретного пользователя для правки ФИО."""

    if callback.message is None or callback.data is None:
        return
    participant_id = int(callback.data.split(":")[-1])
    await state.set_state(AdminStates.waiting_participant_full_name)
    await state.update_data(participant_id=participant_id)
    await callback.answer()
    await callback.message.answer("Введите имя и фамилию пользователя.")


@router.message(AdminStates.waiting_participant_full_name)
async def edit_name_save_handler(
    message: Message,
    state: FSMContext,
    service: SecretSantaService,
) -> None:
    """Функция сохранения ФИО пользователя администратором."""

    data = await state.get_data()
    participant_id = data.get("participant_id")
    if participant_id is None or not message.text:
        await message.answer("Введите имя и фамилию пользователя.")
        return
    try:
        participant = await service.admin_set_full_name(int(participant_id), message.text)
    except InvalidFullNameError:
        await message.answer("Нужно указать имя и фамилию.")
        return
    except DomainError as error:
        await message.answer(str(error))
        return
    await state.clear()
    await message.answer(f"ФИО сохранено: {participant.full_name}.")
