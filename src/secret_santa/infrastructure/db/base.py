"""Модуль получения базового класса моделей SQLAlchemy."""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Класс получения базовой декларативной модели."""
