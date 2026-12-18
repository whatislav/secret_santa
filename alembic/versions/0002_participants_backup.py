"""Модуль миграции таблицы бэкапа пользователей."""

from alembic import op
import sqlalchemy as sa

revision = "0002_participants_backup"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Функция создания таблицы бэкапа пользователей."""

    op.create_table(
        "participants_backup",
        sa.Column("backup_id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("backed_up_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("original_id", sa.Integer(), nullable=False),
        sa.Column("telegram_id", sa.BigInteger(), nullable=False),
        sa.Column("username", sa.String(length=64), nullable=True),
        sa.Column("telegram_first_name", sa.String(length=128), nullable=True),
        sa.Column("telegram_last_name", sa.String(length=128), nullable=True),
        sa.Column("full_name", sa.String(length=255), nullable=True),
        sa.Column("gift_wish", sa.Text(), nullable=True),
        sa.Column("is_activated", sa.Boolean(), nullable=False),
        sa.Column("activated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("has_confirmed_participation", sa.Boolean(), nullable=False),
        sa.Column("confirmed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("has_read_assignment", sa.Boolean(), nullable=False),
        sa.Column("read_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("backup_id"),
    )
    op.create_index("ix_participants_backup_backed_up_at", "participants_backup", ["backed_up_at"])


def downgrade() -> None:
    """Функция удаления таблицы бэкапа пользователей."""

    op.drop_index("ix_participants_backup_backed_up_at", table_name="participants_backup")
    op.drop_table("participants_backup")
