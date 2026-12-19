"""Модуль доменных исключений игры «Тайный Санта»."""


class DomainError(Exception):
    """Класс базовой ошибки доменных правил."""


class RegistrationClosedError(DomainError):
    """Класс ошибки закрытой регистрации после жеребьёвки."""


class ParticipationRequiredError(DomainError):
    """Класс ошибки действия без подтверждённого участия."""


class FullNameRequiredError(DomainError):
    """Класс ошибки отсутствия обязательного имени и фамилии."""


class InvalidFullNameError(DomainError):
    """Класс ошибки некорректного имени и фамилии."""


class DrawAlreadyCompletedError(DomainError):
    """Класс ошибки повторного запуска жеребьёвки."""


class DrawPendingApprovalError(DomainError):
    """Класс ошибки жеребьёвки, которая уже ждёт решения разработчика."""


class DrawNotPendingError(DomainError):
    """Класс ошибки подтверждения или отклонения без ожидающей жеребьёвки."""


class NotEnoughParticipantsError(DomainError):
    """Класс ошибки недостаточного числа участников для жеребьёвки."""


class IncompleteParticipantsError(DomainError):
    """Класс ошибки жеребьёвки при незаполненных ФИО."""


class AssignmentNotFoundError(DomainError):
    """Класс ошибки отсутствия назначения получателя."""


class ParticipantNotFoundError(DomainError):
    """Класс ошибки отсутствия участника."""
