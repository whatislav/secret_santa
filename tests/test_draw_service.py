"""Модуль получения тестов доменной жеребьёвки."""

from secret_santa.domain.entities import Participant
from secret_santa.domain.exceptions import IncompleteParticipantsError, NotEnoughParticipantsError
from secret_santa.domain.services import DrawService


def _participant(participant_id: int, confirmed: bool = True, full_name: str | None = "Имя Фамилия") -> Participant:
    """Функция получения тестового участника."""

    return Participant(
        id=participant_id,
        telegram_id=1000 + participant_id,
        username=f"user{participant_id}",
        telegram_first_name="Имя",
        telegram_last_name="Фамилия",
        full_name=full_name,
        has_confirmed_participation=confirmed,
    )


def test_draw_creates_one_to_one_derangement() -> None:
    """Функция получения проверки связи 1 к 1 без самоназначения."""

    service = DrawService()
    participants = [_participant(index) for index in range(1, 8)]
    assignments = service.draw(participants)

    givers = [item.giver_id for item in assignments]
    receivers = [item.receiver_id for item in assignments]
    assert sorted(givers) == list(range(1, 8))
    assert sorted(receivers) == list(range(1, 8))
    assert all(item.giver_id != item.receiver_id for item in assignments)

    for _ in range(50):
        repeated = service.draw(participants)
        assert all(item.giver_id != item.receiver_id for item in repeated)
        assert sorted(item.receiver_id for item in repeated) == list(range(1, 8))


def test_draw_ignores_unconfirmed_users() -> None:
    """Функция получения проверки, что без подтверждения участия человек не играет."""

    service = DrawService()
    participants = [
        _participant(1),
        _participant(2),
        _participant(3, confirmed=False),
    ]
    assignments = service.draw(participants)
    ids = {item.giver_id for item in assignments} | {item.receiver_id for item in assignments}
    assert ids == {1, 2}


def test_draw_requires_two_participants() -> None:
    """Функция получения проверки минимального числа участников."""

    service = DrawService()
    try:
        service.draw([_participant(1)])
        raise AssertionError("Ожидалась ошибка недостаточного числа участников")
    except NotEnoughParticipantsError:
        pass


def test_draw_requires_full_names() -> None:
    """Функция получения проверки обязательного ФИО перед жеребьёвкой."""

    service = DrawService()
    try:
        service.draw([_participant(1), _participant(2, full_name=None)])
        raise AssertionError("Ожидалась ошибка незаполненного ФИО")
    except IncompleteParticipantsError:
        pass
