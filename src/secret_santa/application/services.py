"""Модуль прикладных сценариев бота «Тайный Санта»."""

from datetime import UTC, datetime

from secret_santa.application.dto import ActivationResult, DrawProposal, DrawResult, PairView, RecipientCard
from secret_santa.application.roles import RoleService
from secret_santa.application.unit_of_work import UnitOfWork
from secret_santa.domain.entities import Assignment, GameStatus, Participant
from secret_santa.domain.exceptions import (
    AssignmentNotFoundError,
    DrawAlreadyCompletedError,
    DrawNotPendingError,
    DrawPendingApprovalError,
    FullNameRequiredError,
    ParticipantNotFoundError,
    ParticipationRequiredError,
    RegistrationClosedError,
)
from secret_santa.domain.services import DrawService
from secret_santa.domain.value_objects import FullName, GiftWish


class SecretSantaService:
    """Класс прикладных сценариев регистрации, жеребьёвки и администрирования."""

    def __init__(
        self,
        uow_factory,
        role_service: RoleService,
        draw_service: DrawService | None = None,
    ) -> None:
        """Метод инициализации сервиса сценариев с зависимостями."""

        self._uow_factory = uow_factory
        self._roles = role_service
        self._draw_service = draw_service or DrawService()

    async def activate_user(
        self,
        telegram_id: int,
        username: str | None,
        telegram_first_name: str | None,
        telegram_last_name: str | None,
    ) -> ActivationResult:
        """Метод активации пользователя после перехода в бота."""

        async with self._uow_factory() as uow:
            game = await uow.game.get()
            if self._roles.is_developer(telegram_id):
                return ActivationResult(
                    participant=None,
                    is_developer=True,
                    is_admin=False,
                    registration_open=game.is_registration_open,
                    game_status=game.status,
                )

            participant = await uow.participants.get_by_telegram_id(telegram_id)
            if participant is None:
                if not game.is_registration_open:
                    raise RegistrationClosedError("Регистрация уже закрыта.")
                participant = Participant(
                    telegram_id=telegram_id,
                    username=username,
                    telegram_first_name=telegram_first_name,
                    telegram_last_name=telegram_last_name,
                    activated_at=datetime.now(UTC),
                )
                participant = await uow.participants.add(participant)
            else:
                participant.refresh_telegram_profile(username, telegram_first_name, telegram_last_name)
                participant = await uow.participants.save(participant)

            return ActivationResult(
                participant=participant,
                is_developer=False,
                is_admin=self._roles.is_admin(telegram_id),
                registration_open=game.is_registration_open,
                game_status=game.status,
            )

    async def confirm_participation(self, telegram_id: int) -> Participant:
        """Метод подтверждения участия пользователя."""

        async with self._uow_factory() as uow:
            game = await uow.game.get()
            participant = await self._require_participant(uow, telegram_id)
            participant.confirm_participation(datetime.now(UTC), game)
            return await uow.participants.save(participant)

    async def set_full_name(self, telegram_id: int, raw_full_name: str) -> Participant:
        """Метод сохранения имени и фамилии пользователя."""

        async with self._uow_factory() as uow:
            game = await uow.game.get()
            game.ensure_registration_open()
            participant = await self._require_participant(uow, telegram_id)
            participant.set_full_name(FullName.parse(raw_full_name))
            return await uow.participants.save(participant)

    async def set_gift_wish(self, telegram_id: int, raw_wish: str | None) -> Participant:
        """Метод сохранения опционального пожелания к подарку."""

        async with self._uow_factory() as uow:
            game = await uow.game.get()
            game.ensure_registration_open()
            participant = await self._require_participant(uow, telegram_id)
            participant.set_gift_wish(GiftWish.parse(raw_wish))
            return await uow.participants.save(participant)

    async def get_participant(self, telegram_id: int) -> Participant:
        """Метод поиска участника по Telegram ID."""

        async with self._uow_factory() as uow:
            return await self._require_participant(uow, telegram_id)

    async def get_game_status(self) -> GameStatus:
        """Метод чтения текущего статуса игры."""

        async with self._uow_factory() as uow:
            game = await uow.game.get()
            return game.status

    async def get_recipient_card(self, telegram_id: int) -> RecipientCard:
        """Метод сборки карточки получателя текущего участника."""

        async with self._uow_factory() as uow:
            game = await uow.game.get()
            if game.status != GameStatus.DRAWN:
                raise AssignmentNotFoundError("Жеребьёвка ещё не проведена.")
            participant = await self._require_participant(uow, telegram_id)
            if not participant.is_ready_for_draw or participant.id is None:
                raise ParticipationRequiredError("Вы не участвуете в жеребьёвке.")
            assignment = await uow.assignments.get_by_giver_id(participant.id)
            if assignment is None:
                raise AssignmentNotFoundError("Получатель ещё не назначен.")
            receiver = await uow.participants.get_by_id(assignment.receiver_id)
            if receiver is None or not receiver.full_name:
                raise ParticipantNotFoundError("Получатель не найден.")
            return self._to_recipient_card(receiver)

    async def mark_assignment_read(self, telegram_id: int) -> Participant:
        """Метод подтверждения прочтения имени получателя."""

        async with self._uow_factory() as uow:
            game = await uow.game.get()
            if game.status != GameStatus.DRAWN:
                raise AssignmentNotFoundError("Жеребьёвка ещё не проведена.")
            participant = await self._require_participant(uow, telegram_id)
            if not participant.has_read_assignment:
                participant.mark_assignment_read(datetime.now(UTC))
                participant = await uow.participants.save(participant)
            return participant

    async def list_activated(self) -> list[Participant]:
        """Метод чтения списка активировавших бота пользователей."""

        async with self._uow_factory() as uow:
            return await uow.participants.list_activated()

    async def list_confirmed(self) -> list[Participant]:
        """Метод чтения списка подтвердивших участие пользователей."""

        participants = await self.list_activated()
        return [person for person in participants if person.has_confirmed_participation]

    async def list_read_confirmations(self) -> list[Participant]:
        """Метод чтения списка подтвердивших прочтение имени."""

        participants = await self.list_activated()
        return [person for person in participants if person.has_read_assignment]

    async def list_wishes(self) -> list[Participant]:
        """Метод чтения списка участников с их пожеланиями."""

        return await self.list_confirmed()

    async def admin_set_full_name(self, participant_id: int, raw_full_name: str) -> Participant:
        """Метод правки имени и фамилии администратором."""

        async with self._uow_factory() as uow:
            game = await uow.game.get()
            game.ensure_registration_open()
            participant = await uow.participants.get_by_id(participant_id)
            if participant is None:
                raise ParticipantNotFoundError("Пользователь не найден.")
            participant.full_name = FullName.parse(raw_full_name).value
            return await uow.participants.save(participant)

    async def propose_draw(self, admin_telegram_id: int) -> DrawProposal:
        """Метод проведения жеребьёвки и отправки пар на подтверждение разработчику."""

        if not self._roles.is_admin(admin_telegram_id):
            raise ParticipationRequiredError("Запустить распределение может только администратор.")
        async with self._uow_factory() as uow:
            game = await uow.game.get()
            if game.status == GameStatus.DRAWN:
                raise DrawAlreadyCompletedError("Жеребьёвка уже проведена.")
            if game.status == GameStatus.PENDING:
                raise DrawPendingApprovalError("Жеребьёвка уже ждёт подтверждения разработчика.")
            participants = await uow.participants.list_activated()
            assignments = self._draw_service.draw(participants)
            await uow.assignments.clear_all()
            await uow.assignments.replace_all(assignments)
            game.mark_pending()
            await uow.game.save(game)
            return self._build_draw_proposal(participants, assignments)

    async def get_pending_proposal(self) -> DrawProposal:
        """Метод чтения пар, которые уже ждут решения разработчика."""

        async with self._uow_factory() as uow:
            game = await uow.game.get()
            if game.status != GameStatus.PENDING:
                raise DrawNotPendingError("Нет жеребьёвки, ожидающей подтверждения.")
            participants = await uow.participants.list_activated()
            assignments = await uow.assignments.list_all()
            return self._build_draw_proposal(participants, assignments)

    async def approve_draw(self, developer_telegram_id: int) -> list[DrawResult]:
        """Метод подтверждения жеребьёвки разработчиком и закрытия регистрации."""

        if not self._roles.is_developer(developer_telegram_id):
            raise ParticipationRequiredError("Подтвердить жеребьёвку может только разработчик.")
        async with self._uow_factory() as uow:
            game = await uow.game.get()
            if game.status != GameStatus.PENDING:
                raise DrawNotPendingError("Нет жеребьёвки, ожидающей подтверждения.")
            participants = await uow.participants.list_activated()
            assignments = await uow.assignments.list_all()
            game.mark_drawn()
            await uow.game.save(game)
            return self._build_draw_proposal(participants, assignments).results

    async def reject_draw(self, developer_telegram_id: int) -> None:
        """Метод отклонения жеребьёвки разработчиком и возврата к набору участников."""

        if not self._roles.is_developer(developer_telegram_id):
            raise ParticipationRequiredError("Отклонить жеребьёвку может только разработчик.")
        async with self._uow_factory() as uow:
            game = await uow.game.get()
            if game.status != GameStatus.PENDING:
                raise DrawNotPendingError("Нет жеребьёвки, ожидающей подтверждения.")
            await uow.assignments.clear_all()
            game.reopen_registration()
            await uow.game.save(game)

    def _build_draw_proposal(
        self,
        participants: list[Participant],
        assignments: list[Assignment],
    ) -> DrawProposal:
        """Метод сборки пар и карточек получателей по результатам жеребьёвки."""

        by_id = {person.id: person for person in participants}
        pairs: list[PairView] = []
        results: list[DrawResult] = []
        for assignment in assignments:
            giver = by_id[assignment.giver_id]
            receiver = by_id[assignment.receiver_id]
            pairs.append(PairView(giver=giver, receiver=receiver))
            results.append(
                DrawResult(
                    giver_telegram_id=giver.telegram_id,
                    recipient=self._to_recipient_card(receiver),
                )
            )
        return DrawProposal(pairs=pairs, results=results)

    async def list_pairs(self, viewer_telegram_id: int, include_admin_pair: bool) -> list[PairView]:
        """Метод чтения пар для админ-панели с учётом роли зрителя."""

        async with self._uow_factory() as uow:
            game = await uow.game.get()
            if game.status != GameStatus.DRAWN:
                raise AssignmentNotFoundError("Жеребьёвка ещё не проведена.")
            assignments = await uow.assignments.list_all()
            participants = {person.id: person for person in await uow.participants.list_activated()}
            pairs: list[PairView] = []
            hide_admin_pair = self._roles.is_admin(viewer_telegram_id) and not include_admin_pair
            admin_participant = next(
                (person for person in participants.values() if self._roles.is_admin(person.telegram_id)),
                None,
            )
            for assignment in assignments:
                giver = participants[assignment.giver_id]
                receiver = participants[assignment.receiver_id]
                if hide_admin_pair and admin_participant and giver.id == admin_participant.id:
                    continue
                pairs.append(PairView(giver=giver, receiver=receiver))
            return pairs

    async def get_admin_pair(self) -> PairView:
        """Метод чтения пары администратора для отдельного просмотра."""

        async with self._uow_factory() as uow:
            game = await uow.game.get()
            if game.status != GameStatus.DRAWN:
                raise AssignmentNotFoundError("Жеребьёвка ещё не проведена.")
            participants = await uow.participants.list_activated()
            admin = next((person for person in participants if self._roles.is_admin(person.telegram_id)), None)
            if admin is None or admin.id is None:
                raise ParticipantNotFoundError("Администратор ещё не участвует в игре.")
            assignment = await uow.assignments.get_by_giver_id(admin.id)
            if assignment is None:
                raise AssignmentNotFoundError("Пара администратора не найдена.")
            receiver = await uow.participants.get_by_id(assignment.receiver_id)
            if receiver is None:
                raise ParticipantNotFoundError("Получатель администратора не найден.")
            return PairView(giver=admin, receiver=receiver)

    async def backup_and_clear_users(self, developer_telegram_id: int) -> int:
        """Метод бэкапа пользователей и очистки основной таблицы разработчиком."""

        if not self._roles.is_developer(developer_telegram_id):
            raise ParticipationRequiredError("Команда доступна только разработчику.")
        async with self._uow_factory() as uow:
            copied = await uow.participants.backup_and_clear()
            game = await uow.game.get()
            game.reopen_registration()
            await uow.game.save(game)
            return copied

    async def list_broadcast_recipients(self) -> list[Participant]:
        """Метод отбора участников для текстовой рассылки."""

        confirmed = await self.list_confirmed()
        return [person for person in confirmed if person.full_name]

    async def _require_participant(self, uow: UnitOfWork, telegram_id: int) -> Participant:
        """Метод проверки существующего участника или ошибки."""

        if self._roles.is_developer(telegram_id):
            raise ParticipationRequiredError("Разработчик не участвует в игре.")
        participant = await uow.participants.get_by_telegram_id(telegram_id)
        if participant is None:
            raise ParticipantNotFoundError("Сначала активируйте бота командой /start.")
        return participant

    def _to_recipient_card(self, receiver: Participant) -> RecipientCard:
        """Метод сборки карточки получателя из данных участника."""

        if not receiver.full_name:
            raise FullNameRequiredError("У получателя не указано имя и фамилия.")
        return RecipientCard(
            telegram_id=receiver.telegram_id,
            username=receiver.username,
            full_name=receiver.full_name,
            gift_wish=receiver.gift_wish,
            profile_url=f"tg://user?id={receiver.telegram_id}",
        )
