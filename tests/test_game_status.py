"""Модуль тестов статусов игры и закрытия регистрации."""

from secret_santa.domain.entities import Game, GameStatus
from secret_santa.domain.exceptions import RegistrationClosedError


def test_pending_closes_registration() -> None:
    """Функция проверки закрытия набора после отправки пар на подтверждение."""

    game = Game()
    game.mark_pending()

    assert game.status == GameStatus.PENDING
    assert not game.is_registration_open
    try:
        game.ensure_registration_open()
        raise AssertionError("Ожидалась ошибка закрытой регистрации")
    except RegistrationClosedError:
        pass


def test_reject_reopens_registration() -> None:
    """Функция проверки возврата к набору после отклонения жеребьёвки."""

    game = Game()
    game.mark_pending()
    game.reopen_registration()

    assert game.status == GameStatus.REGISTRATION
    assert game.is_registration_open
    game.ensure_registration_open()


def test_approved_draw_keeps_registration_closed() -> None:
    """Функция проверки закрытого набора после подтверждения жеребьёвки."""

    game = Game()
    game.mark_pending()
    game.mark_drawn()

    assert game.status == GameStatus.DRAWN
    assert not game.is_registration_open
