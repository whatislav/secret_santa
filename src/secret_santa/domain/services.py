"""Модуль получения доменных сервисов жеребьёвки."""

import random
from collections.abc import Sequence

from secret_santa.domain.entities import Assignment, Participant
from secret_santa.domain.exceptions import (
    IncompleteParticipantsError,
    NotEnoughParticipantsError,
)


class DrawService:
    """Класс получения случайного распределения тайного санты без самоназначения."""

    def collect_ready_participants(self, participants: Sequence[Participant]) -> list[Participant]:
        """Метод получения участников, подтвердивших участие и указавших ФИО."""

        confirmed = [person for person in participants if person.has_confirmed_participation]
        incomplete = [person for person in confirmed if not person.full_name]
        if incomplete:
            raise IncompleteParticipantsError(
                "Не все подтвердившие участие указали имя и фамилию."
            )
        return [person for person in confirmed if person.is_ready_for_draw]

    def draw(self, participants: Sequence[Participant]) -> list[Assignment]:
        """Метод получения пар 1 к 1 без пересечений и самоназначения."""

        ready = self.collect_ready_participants(participants)
        if len(ready) < 2:
            raise NotEnoughParticipantsError("Для жеребьёвки нужно минимум два участника.")

        ids = [person.id for person in ready]
        if any(person_id is None for person_id in ids):
            raise NotEnoughParticipantsError("У участников отсутствуют идентификаторы.")

        giver_ids = [int(person_id) for person_id in ids]
        receiver_ids = self._derangement(giver_ids)
        return [
            Assignment(giver_id=giver_id, receiver_id=receiver_id)
            for giver_id, receiver_id in zip(giver_ids, receiver_ids, strict=True)
        ]

    def _derangement(self, participant_ids: list[int]) -> list[int]:
        """Метод получения перестановки без неподвижных точек алгоритмом Саттоло."""

        shuffled = participant_ids[:]
        for index in range(len(shuffled) - 1, 0, -1):
            swap_with = random.randrange(index)
            shuffled[index], shuffled[swap_with] = shuffled[swap_with], shuffled[index]
        return shuffled
