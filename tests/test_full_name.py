"""Модуль получения тестов обязательного имени и фамилии."""

from secret_santa.domain.exceptions import InvalidFullNameError
from secret_santa.domain.value_objects import FullName, GiftWish


def test_full_name_requires_two_parts() -> None:
    """Функция получения проверки, что одно слово не принимается как ФИО."""

    try:
        FullName.parse("Анна")
        raise AssertionError("Ожидалась ошибка неполного ФИО")
    except InvalidFullNameError:
        pass


def test_full_name_accepts_name_and_surname() -> None:
    """Функция получения проверки корректного имени и фамилии."""

    assert FullName.parse("  Анна   Иванова ").value == "Анна Иванова"


def test_empty_wish_is_optional() -> None:
    """Функция получения проверки опционального пустого пожелания."""

    assert GiftWish.parse("-").value is None
    assert GiftWish.parse("книга").value == "книга"
