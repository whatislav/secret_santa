"""Модуль получения настроек приложения из переменных окружения."""

from urllib.parse import quote_plus

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Класс получения настроек бота, ролей и подключения к PostgreSQL."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    bot_token: str = Field(alias="BOT_TOKEN")
    admin_telegram_id: int = Field(alias="ADMIN_TELEGRAM_ID")
    developer_telegram_id: int = Field(alias="DEVELOPER_TELEGRAM_ID")
    postgres_user: str = Field(alias="POSTGRES_USER")
    postgres_password: str = Field(alias="POSTGRES_PASSWORD")
    postgres_db: str = Field(alias="POSTGRES_DB")
    postgres_host: str = Field(default="cnpg-dbsanta-rw", alias="POSTGRES_HOST")
    postgres_port: int = Field(default=5432, alias="POSTGRES_PORT")
    postgres_ssl: bool = Field(default=False, alias="POSTGRES_SSL")

    @property
    def database_url(self) -> str:
        """Метод получения строки подключения к PostgreSQL для asyncpg."""

        user = quote_plus(self.postgres_user)
        password = quote_plus(self.postgres_password)
        return (
            f"postgresql+asyncpg://{user}:{password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )


def get_settings() -> Settings:
    """Функция получения загруженных настроек приложения."""

    return Settings()
