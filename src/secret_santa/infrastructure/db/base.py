"""Модуль базового класса моделей SQLAlchemy."""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Класс базовой декларативной модели."""
