"""Модуль миграции уникального ключа бэкапа пользователей."""

from alembic import op

revision = "0003_participants_backup_upsert"
down_revision = "0002_participants_backup"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Функция добавления уникального ограничения telegram_id для UPSERT бэкапа."""

    op.create_unique_constraint(
        "uq_participants_backup_telegram_id",
        "participants_backup",
        ["telegram_id"],
    )


def downgrade() -> None:
    """Функция удаления уникального ограничения бэкапа пользователей."""

    op.drop_constraint("uq_participants_backup_telegram_id", "participants_backup", type_="unique")
