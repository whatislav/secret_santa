"""Модуль репозиториев PostgreSQL."""

from datetime import UTC, datetime

from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from secret_santa.domain.entities import Assignment, Game, GameStatus, Participant
from secret_santa.infrastructure.db.mappers import (
    apply_participant_to_model,
    assignment_to_domain,
    game_to_domain,
    participant_to_domain,
)
from secret_santa.infrastructure.db.models import (
    AssignmentModel,
    GameStateModel,
    ParticipantBackupModel,
    ParticipantModel,
)


class SqlAlchemyParticipantRepository:
    """Класс хранилища участников в PostgreSQL."""

    def __init__(self, session: AsyncSession) -> None:
        """Метод инициализации репозитория участников с текущей сессией."""

        self._session = session

    async def get_by_telegram_id(self, telegram_id: int) -> Participant | None:
        """Метод поиска участника по Telegram ID."""

        result = await self._session.execute(
            select(ParticipantModel).where(ParticipantModel.telegram_id == telegram_id)
        )
        model = result.scalar_one_or_none()
        return participant_to_domain(model) if model else None

    async def get_by_id(self, participant_id: int) -> Participant | None:
        """Метод поиска участника по внутреннему идентификатору."""

        model = await self._session.get(ParticipantModel, participant_id)
        return participant_to_domain(model) if model else None

    async def list_activated(self) -> list[Participant]:
        """Метод списка всех активировавших бота пользователей."""

        result = await self._session.execute(
            select(ParticipantModel).order_by(ParticipantModel.activated_at, ParticipantModel.id)
        )
        return [participant_to_domain(model) for model in result.scalars().all()]

    async def add(self, participant: Participant) -> Participant:
        """Метод сохранения нового участника."""

        model = ParticipantModel(telegram_id=participant.telegram_id)
        apply_participant_to_model(participant, model)
        self._session.add(model)
        await self._session.flush()
        participant.id = model.id
        participant.activated_at = model.activated_at
        return participant

    async def save(self, participant: Participant) -> Participant:
        """Метод обновления участника."""

        if participant.id is None:
            return await self.add(participant)
        model = await self._session.get(ParticipantModel, participant.id)
        if model is None:
            return await self.add(participant)
        apply_participant_to_model(participant, model)
        await self._session.flush()
        return participant

    async def backup_and_clear(self) -> int:
        """Метод копирования пользователей в бэкап и очистки основной таблицы."""

        result = await self._session.execute(select(ParticipantModel).order_by(ParticipantModel.id))
        participants = list(result.scalars().all())
        if not participants:
            return 0

        backed_up_at = datetime.now(UTC)
        current_telegram_ids = [model.telegram_id for model in participants]
        for model in participants:
            statement = insert(ParticipantBackupModel).values(
                backed_up_at=backed_up_at,
                original_id=model.id,
                telegram_id=model.telegram_id,
                username=model.username,
                telegram_first_name=model.telegram_first_name,
                telegram_last_name=model.telegram_last_name,
                full_name=model.full_name,
                gift_wish=model.gift_wish,
                is_activated=model.is_activated,
                activated_at=model.activated_at,
                has_confirmed_participation=model.has_confirmed_participation,
                confirmed_at=model.confirmed_at,
                has_read_assignment=model.has_read_assignment,
                read_at=model.read_at,
            )
            statement = statement.on_conflict_do_update(
                constraint="uq_participants_backup_telegram_id",
                set_={
                    "backed_up_at": statement.excluded.backed_up_at,
                    "original_id": statement.excluded.original_id,
                    "username": statement.excluded.username,
                    "telegram_first_name": statement.excluded.telegram_first_name,
                    "telegram_last_name": statement.excluded.telegram_last_name,
                    "full_name": statement.excluded.full_name,
                    "gift_wish": statement.excluded.gift_wish,
                    "is_activated": statement.excluded.is_activated,
                    "activated_at": statement.excluded.activated_at,
                    "has_confirmed_participation": statement.excluded.has_confirmed_participation,
                    "confirmed_at": statement.excluded.confirmed_at,
                    "has_read_assignment": statement.excluded.has_read_assignment,
                    "read_at": statement.excluded.read_at,
                },
            )
            await self._session.execute(statement)
        await self._session.execute(
            delete(ParticipantBackupModel).where(
                ParticipantBackupModel.telegram_id.not_in(current_telegram_ids)
            )
        )
        await self._session.flush()
        await self._session.execute(delete(AssignmentModel))
        await self._session.execute(delete(ParticipantModel))
        await self._session.flush()
        return len(participants)


class SqlAlchemyAssignmentRepository:
    """Класс хранилища пар тайного санты."""

    def __init__(self, session: AsyncSession) -> None:
        """Метод инициализации репозитория пар с текущей сессией."""

        self._session = session

    async def list_all(self) -> list[Assignment]:
        """Метод списка всех сохранённых пар."""

        result = await self._session.execute(select(AssignmentModel).order_by(AssignmentModel.id))
        return [assignment_to_domain(model) for model in result.scalars().all()]

    async def get_by_giver_id(self, giver_id: int) -> Assignment | None:
        """Метод поиска пары по идентификатору дарителя."""

        result = await self._session.execute(
            select(AssignmentModel).where(AssignmentModel.giver_id == giver_id)
        )
        model = result.scalar_one_or_none()
        return assignment_to_domain(model) if model else None

    async def replace_all(self, assignments: list[Assignment]) -> None:
        """Метод сохранения нового набора пар."""

        await self.clear_all()
        self._session.add_all(
            [
                AssignmentModel(giver_id=item.giver_id, receiver_id=item.receiver_id)
                for item in assignments
            ]
        )
        await self._session.flush()

    async def clear_all(self) -> None:
        """Метод удаления всех сохранённых пар."""

        await self._session.execute(delete(AssignmentModel))
        await self._session.flush()


class SqlAlchemyGameRepository:
    """Класс хранилища состояния игры."""

    def __init__(self, session: AsyncSession) -> None:
        """Метод инициализации репозитория игры с текущей сессией."""

        self._session = session

    async def get(self) -> Game:
        """Метод чтения текущего состояния игры."""

        model = await self._session.get(GameStateModel, 1)
        if model is None:
            model = GameStateModel(id=1, status=GameStatus.REGISTRATION.value)
            self._session.add(model)
            await self._session.flush()
        return game_to_domain(model)

    async def save(self, game: Game) -> Game:
        """Метод сохранения состояния игры."""

        model = await self._session.get(GameStateModel, 1)
        if model is None:
            model = GameStateModel(id=1, status=game.status.value)
            self._session.add(model)
        else:
            model.status = game.status.value
        await self._session.flush()
        return game
