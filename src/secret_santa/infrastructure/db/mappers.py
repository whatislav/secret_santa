"""Модуль получения преобразований ORM-моделей в доменные сущности."""

from secret_santa.domain.entities import Assignment, Game, GameStatus, Participant
from secret_santa.infrastructure.db.models import AssignmentModel, GameStateModel, ParticipantModel


def participant_to_domain(model: ParticipantModel) -> Participant:
    """Функция получения доменного участника из ORM-модели."""

    return Participant(
        id=model.id,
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


def apply_participant_to_model(participant: Participant, model: ParticipantModel) -> None:
    """Функция получения записи доменного участника в ORM-модель."""

    model.telegram_id = participant.telegram_id
    model.username = participant.username
    model.telegram_first_name = participant.telegram_first_name
    model.telegram_last_name = participant.telegram_last_name
    model.full_name = participant.full_name
    model.gift_wish = participant.gift_wish
    model.is_activated = participant.is_activated
    if participant.activated_at is not None:
        model.activated_at = participant.activated_at
    model.has_confirmed_participation = participant.has_confirmed_participation
    model.confirmed_at = participant.confirmed_at
    model.has_read_assignment = participant.has_read_assignment
    model.read_at = participant.read_at


def assignment_to_domain(model: AssignmentModel) -> Assignment:
    """Функция получения доменной пары из ORM-модели."""

    return Assignment(giver_id=model.giver_id, receiver_id=model.receiver_id)


def game_to_domain(model: GameStateModel) -> Game:
    """Функция получения доменного состояния игры из ORM-модели."""

    return Game(status=GameStatus(model.status))
