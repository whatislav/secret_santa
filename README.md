# Тайный Санта

Telegram-бот для жеребьёвки «Тайный Санта». Техническое задание лежит в [TZ.md](TZ.md).

## Стек

- Docker
- Python 3.12
- aiogram 3
- PostgreSQL
- SQLAlchemy 2, Alembic
- Хостинг: Amvera

На Amvera `docker-compose.yml` не используется. Бот собирается из `Dockerfile`, база — отдельный managed PostgreSQL с внутренним адресом `cnpg-dbsanta-rw`.

## Переменные окружения

Их нужно задать в проекте бота на Amvera, раздел «Переменные». Файл `.env` в образ не копируется.

- `BOT_TOKEN` — токен бота
- `ADMIN_TELEGRAM_ID` — ID администратора, он участвует в игре
- `DEVELOPER_TELEGRAM_ID` — ID разработчика, он администрирует, но не участвует
- `POSTGRES_USER` — пользователь БД
- `POSTGRES_PASSWORD` — пароль БД
- `POSTGRES_DB` — имя БД
- `POSTGRES_HOST` — `cnpg-dbsanta-rw`
- `POSTGRES_PORT` — `5432`
- `POSTGRES_SSL` — `false` для внутренней сети Amvera

Пример значений есть в [.env.example](.env.example).

Бот и PostgreSQL должны быть в одном регионе Amvera.

## Запуск на Amvera

1. Создайте проект PostgreSQL `dbsanta` и дождитесь статуса запуска.
2. Создайте Docker-проект бота в том же регионе.
3. Задайте переменные окружения бота.
4. Загрузите код с `Dockerfile` и `amvera.yml`.
5. Соберите и запустите проект.

При старте контейнер ждёт PostgreSQL, применяет миграции и начинает polling.

## Локальная проверка

Для локального Postgres можно использовать Docker Compose. В `.env` для локальной базы укажите свои `POSTGRES_USER`, `POSTGRES_PASSWORD` и `POSTGRES_DB`; Compose сам подставит `POSTGRES_HOST=db`.

```bash
copy .env.example .env
docker compose up --build
```

Без Docker:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
alembic upgrade head
python -m secret_santa.main
```

Тесты жеребьёвки:

```bash
pytest
```

## Команды бота

- `/start` — приветствие и активация
- `/admin` — админ-панель для администратора и разработчика
- `/recipient` — повторно показать своего получателя после подтверждённой жеребьёвки
- `/backup_users` — только для разработчика: UPSERT пользователей в `participants_backup` с затиранием прошлого снимка и очистка основной таблицы

Жеребьёвка идёт так: администратор нажимает «Провести жеребьёвку», пары приходят разработчику, он подтверждает или отклоняет. После подтверждения имена уходят участникам. После отклонения сообщение получает только администратор, и распределение можно запустить заново.
