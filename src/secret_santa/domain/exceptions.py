"""Модуль получения доменных исключений игры «Тайный Санта»."""


class DomainError(Exception):
    """Класс получения базовой ошибки доменных правил."""


class RegistrationClosedError(DomainError):
    """Класс получения ошибки закрытой регистрации после жеребьёвки."""


class ParticipationRequiredError(DomainError):
    """Класс получения ошибки действия без подтверждённого участия."""


class FullNameRequiredError(DomainError):
    """Класс получения ошибки отсутствия обязательного имени и фамилии."""


class InvalidFullNameError(DomainError):
    """Класс получения ошибки некорректного имени и фамилии."""


class DrawAlreadyCompletedError(DomainError):
    """Класс получения ошибки повторного запуска жеребьёвки."""


class NotEnoughParticipantsError(DomainError):
    """Класс получения ошибки недостаточного числа участников для жеребьёвки."""


class IncompleteParticipantsError(DomainError):
    """Класс получения ошибки жеребьёвки при незаполненных ФИО."""


class AssignmentNotFoundError(DomainError):
    """Класс получения ошибки отсутствия назначения получателя."""


class ParticipantNotFoundError(DomainError):
    """Класс получения ошибки отсутствия участника."""
