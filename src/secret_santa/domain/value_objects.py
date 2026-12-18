"""Модуль получения объектов-значений доменного слоя."""

from dataclasses import dataclass

from secret_santa.domain.exceptions import InvalidFullNameError


@dataclass(frozen=True, slots=True)
class FullName:
    """Класс получения проверенного имени и фамилии участника."""

    value: str

    @classmethod
    def parse(cls, raw_value: str) -> "FullName":
        """Метод получения имени и фамилии из пользовательского ввода."""

        normalized = " ".join(raw_value.split())
        parts = normalized.split(" ")
        if len(parts) < 2 or any(len(part) < 2 for part in parts[:2]):
            raise InvalidFullNameError("Нужно указать имя и фамилию.")
        return cls(value=normalized)


@dataclass(frozen=True, slots=True)
class GiftWish:
    """Класс получения опционального пожелания к подарку."""

    value: str | None

    @classmethod
    def parse(cls, raw_value: str | None) -> "GiftWish":
        """Метод получения пожелания из пользовательского ввода."""

        if raw_value is None:
            return cls(value=None)
        normalized = " ".join(raw_value.split())
        if not normalized or normalized == "-":
            return cls(value=None)
        return cls(value=normalized[:1000])
