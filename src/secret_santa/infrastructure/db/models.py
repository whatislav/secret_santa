"""Модуль получения ORM-моделей PostgreSQL."""

from datetime import datetime

from sqlalchemy import BigInteger, Boolean, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from secret_santa.infrastructure.db.base import Base


class ParticipantModel(Base):
    """Класс получения таблицы пользователей и участников бота."""

    __tablename__ = "participants"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    telegram_id: Mapped[int] = mapped_column(BigInteger, unique=True, nullable=False, index=True)
    username: Mapped[str | None] = mapped_column(String(64), nullable=True)
    telegram_first_name: Mapped[str | None] = mapped_column(String(128), nullable=True)
    telegram_last_name: Mapped[str | None] = mapped_column(String(128), nullable=True)
    full_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    gift_wish: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_activated: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    activated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    has_confirmed_participation: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    confirmed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    has_read_assignment: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    read_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    given_assignment: Mapped["AssignmentModel | None"] = relationship(
        back_populates="giver",
        foreign_keys="AssignmentModel.giver_id",
        uselist=False,
    )


class AssignmentModel(Base):
    """Класс получения таблицы пар тайного санты."""

    __tablename__ = "assignments"
    __table_args__ = (
        UniqueConstraint("giver_id", name="uq_assignments_giver_id"),
        UniqueConstraint("receiver_id", name="uq_assignments_receiver_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    giver_id: Mapped[int] = mapped_column(ForeignKey("participants.id"), nullable=False)
    receiver_id: Mapped[int] = mapped_column(ForeignKey("participants.id"), nullable=False)

    giver: Mapped[ParticipantModel] = relationship(foreign_keys=[giver_id], back_populates="given_assignment")
    receiver: Mapped[ParticipantModel] = relationship(foreign_keys=[receiver_id])


class GameStateModel(Base):
    """Класс получения таблицы состояния игры."""

    __tablename__ = "game_state"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="registration")
