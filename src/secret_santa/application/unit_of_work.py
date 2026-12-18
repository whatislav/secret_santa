"""Модуль получения единицы работы с репозиториями."""

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from secret_santa.infrastructure.db.repositories import (
    SqlAlchemyAssignmentRepository,
    SqlAlchemyGameRepository,
    SqlAlchemyParticipantRepository,
)


class UnitOfWork:
    """Класс получения транзакционного доступа к репозиториям."""

    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        """Метод получения единицы работы с фабрикой сессий."""

        self._session_factory = session_factory
        self.session: AsyncSession | None = None
        self.participants: SqlAlchemyParticipantRepository | None = None
        self.assignments: SqlAlchemyAssignmentRepository | None = None
        self.game: SqlAlchemyGameRepository | None = None

    async def __aenter__(self) -> "UnitOfWork":
        """Метод получения открытой транзакции и репозиториев."""

        self.session = self._session_factory()
        self.participants = SqlAlchemyParticipantRepository(self.session)
        self.assignments = SqlAlchemyAssignmentRepository(self.session)
        self.game = SqlAlchemyGameRepository(self.session)
        return self

    async def __aexit__(self, exc_type, exc, traceback) -> None:
        """Метод получения закрытия транзакции с фиксацией или откатом."""

        if self.session is None:
            return
        if exc_type is not None:
            await self.session.rollback()
        else:
            await self.session.commit()
        await self.session.close()
