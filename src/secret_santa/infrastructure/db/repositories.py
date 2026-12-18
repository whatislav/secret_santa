"""Модуль получения репозиториев PostgreSQL."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from secret_santa.domain.entities import Assignment, Game, GameStatus, Participant
from secret_santa.infrastructure.db.mappers import (
    apply_participant_to_model,
    assignment_to_domain,
    game_to_domain,
    participant_to_domain,
)
from secret_santa.infrastructure.db.models import AssignmentModel, GameStateModel, ParticipantModel


class SqlAlchemyParticipantRepository:
    """Класс получения хранилища участников в PostgreSQL."""

    def __init__(self, session: AsyncSession) -> None:
        """Метод получения репозитория участников с текущей сессией."""

        self._session = session

    async def get_by_telegram_id(self, telegram_id: int) -> Participant | None:
        """Метод получения участника по Telegram ID."""

        result = await self._session.execute(
            select(ParticipantModel).where(ParticipantModel.telegram_id == telegram_id)
        )
        model = result.scalar_one_or_none()
        return participant_to_domain(model) if model else None

    async def get_by_id(self, participant_id: int) -> Participant | None:
        """Метод получения участника по внутреннему идентификатору."""

        model = await self._session.get(ParticipantModel, participant_id)
        return participant_to_domain(model) if model else None

    async def list_activated(self) -> list[Participant]:
        """Метод получения всех активировавших бота пользователей."""

        result = await self._session.execute(
            select(ParticipantModel).order_by(ParticipantModel.activated_at, ParticipantModel.id)
        )
        return [participant_to_domain(model) for model in result.scalars().all()]

    async def add(self, participant: Participant) -> Participant:
        """Метод получения сохранённого нового участника."""

        model = ParticipantModel(telegram_id=participant.telegram_id)
        apply_participant_to_model(participant, model)
        self._session.add(model)
        await self._session.flush()
        participant.id = model.id
        participant.activated_at = model.activated_at
        return participant

    async def save(self, participant: Participant) -> Participant:
        """Метод получения обновлённого участника."""

        if participant.id is None:
            return await self.add(participant)
        model = await self._session.get(ParticipantModel, participant.id)
        if model is None:
            return await self.add(participant)
        apply_participant_to_model(participant, model)
        await self._session.flush()
        return participant


class SqlAlchemyAssignmentRepository:
    """Класс получения хранилища пар тайного санты."""

    def __init__(self, session: AsyncSession) -> None:
        """Метод получения репозитория пар с текущей сессией."""

        self._session = session

    async def list_all(self) -> list[Assignment]:
        """Метод получения всех сохранённых пар."""

        result = await self._session.execute(select(AssignmentModel).order_by(AssignmentModel.id))
        return [assignment_to_domain(model) for model in result.scalars().all()]

    async def get_by_giver_id(self, giver_id: int) -> Assignment | None:
        """Метод получения пары по идентификатору дарителя."""

        result = await self._session.execute(
            select(AssignmentModel).where(AssignmentModel.giver_id == giver_id)
        )
        model = result.scalar_one_or_none()
        return assignment_to_domain(model) if model else None

    async def replace_all(self, assignments: list[Assignment]) -> None:
        """Метод получения сохранения нового набора пар."""

        self._session.add_all(
            [
                AssignmentModel(giver_id=item.giver_id, receiver_id=item.receiver_id)
                for item in assignments
            ]
        )
        await self._session.flush()


class SqlAlchemyGameRepository:
    """Класс получения хранилища состояния игры."""

    def __init__(self, session: AsyncSession) -> None:
        """Метод получения репозитория игры с текущей сессией."""

        self._session = session

    async def get(self) -> Game:
        """Метод получения текущего состояния игры."""

        model = await self._session.get(GameStateModel, 1)
        if model is None:
            model = GameStateModel(id=1, status=GameStatus.REGISTRATION.value)
            self._session.add(model)
            await self._session.flush()
        return game_to_domain(model)

    async def save(self, game: Game) -> Game:
        """Метод получения сохранённого состояния игры."""

        model = await self._session.get(GameStateModel, 1)
        if model is None:
            model = GameStateModel(id=1, status=game.status.value)
            self._session.add(model)
        else:
            model.status = game.status.value
        await self._session.flush()
        return game
