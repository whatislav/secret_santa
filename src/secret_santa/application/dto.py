"""Модуль объектов передачи данных прикладного слоя."""

from dataclasses import dataclass

from secret_santa.domain.entities import GameStatus, Participant


@dataclass(frozen=True, slots=True)
class RecipientCard:
    """Класс карточки выпавшего получателя."""

    telegram_id: int
    username: str | None
    full_name: str
    gift_wish: str | None
    profile_url: str


@dataclass(frozen=True, slots=True)
class PairView:
    """Класс пары для админского просмотра."""

    giver: Participant
    receiver: Participant


@dataclass(frozen=True, slots=True)
class DrawResult:
    """Класс результата жеребьёвки для уведомления участников."""

    giver_telegram_id: int
    recipient: RecipientCard


@dataclass(frozen=True, slots=True)
class DrawProposal:
    """Класс предложенной жеребьёвки для проверки разработчиком."""

    pairs: list[PairView]
    results: list[DrawResult]


@dataclass(frozen=True, slots=True)
class ActivationResult:
    """Класс результата активации пользователя в боте."""

    participant: Participant | None
    is_developer: bool
    is_admin: bool
    registration_open: bool
    game_status: GameStatus
