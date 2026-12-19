"""Модуль доменных сущностей игры «Тайный Санта»."""

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

from secret_santa.domain.exceptions import (
    FullNameRequiredError,
    ParticipationRequiredError,
    RegistrationClosedError,
)
from secret_santa.domain.value_objects import FullName, GiftWish


class GameStatus(StrEnum):
    """Класс статуса игры."""

    REGISTRATION = "registration"
    PENDING = "pending"
    DRAWN = "drawn"


@dataclass(slots=True)
class Game:
    """Класс доменной модели состояния текущей игры."""

    status: GameStatus = GameStatus.REGISTRATION

    @property
    def is_registration_open(self) -> bool:
        """Метод проверки открытой регистрации."""

        return self.status == GameStatus.REGISTRATION

    def ensure_registration_open(self) -> None:
        """Метод проверки, что регистрация ещё открыта."""

        if not self.is_registration_open:
            raise RegistrationClosedError("Регистрация уже закрыта.")

    def mark_pending(self) -> None:
        """Метод перевода игры в состояние ожидания подтверждения жеребьёвки."""

        self.status = GameStatus.PENDING

    def mark_drawn(self) -> None:
        """Метод перевода игры в состояние завершённой жеребьёвки."""

        self.status = GameStatus.DRAWN

    def reopen_registration(self) -> None:
        """Метод возврата игры к набору участников."""

        self.status = GameStatus.REGISTRATION


@dataclass(slots=True)
class Participant:
    """Класс доменной модели участника или активированного пользователя бота."""

    telegram_id: int
    username: str | None
    telegram_first_name: str | None
    telegram_last_name: str | None
    full_name: str | None = None
    gift_wish: str | None = None
    is_activated: bool = True
    activated_at: datetime | None = None
    has_confirmed_participation: bool = False
    confirmed_at: datetime | None = None
    has_read_assignment: bool = False
    read_at: datetime | None = None
    id: int | None = None

    @property
    def display_name(self) -> str:
        """Метод отображаемого имени участника."""

        if self.full_name:
            return self.full_name
        if self.username:
            return f"@{self.username}"
        telegram_name = " ".join(
            part for part in [self.telegram_first_name, self.telegram_last_name] if part
        )
        return telegram_name or str(self.telegram_id)

    @property
    def is_ready_for_draw(self) -> bool:
        """Метод проверки готовности к жеребьёвке."""

        return self.has_confirmed_participation and bool(self.full_name)

    def refresh_telegram_profile(
        self,
        username: str | None,
        telegram_first_name: str | None,
        telegram_last_name: str | None,
    ) -> None:
        """Метод обновления ника и профиля из Telegram."""

        self.username = username
        self.telegram_first_name = telegram_first_name
        self.telegram_last_name = telegram_last_name

    def confirm_participation(self, confirmed_at: datetime, game: Game) -> None:
        """Метод подтверждения участия в игре."""

        game.ensure_registration_open()
        self.has_confirmed_participation = True
        self.confirmed_at = confirmed_at

    def set_full_name(self, full_name: FullName) -> None:
        """Метод сохранения обязательного имени и фамилии."""

        if not self.has_confirmed_participation:
            raise ParticipationRequiredError("Сначала подтвердите участие.")
        self.full_name = full_name.value

    def set_gift_wish(self, gift_wish: GiftWish) -> None:
        """Метод сохранения опционального пожелания к подарку."""

        if not self.has_confirmed_participation:
            raise ParticipationRequiredError("Сначала подтвердите участие.")
        if not self.full_name:
            raise FullNameRequiredError("Сначала укажите имя и фамилию.")
        self.gift_wish = gift_wish.value

    def mark_assignment_read(self, read_at: datetime) -> None:
        """Метод отметки о прочтении имени получателя."""

        self.has_read_assignment = True
        self.read_at = read_at


@dataclass(frozen=True, slots=True)
class Assignment:
    """Класс доменной модели пары «даритель — получатель»."""

    giver_id: int
    receiver_id: int
