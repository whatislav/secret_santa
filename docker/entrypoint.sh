#!/bin/sh
set -e

python -m secret_santa.wait_for_db
alembic upgrade head
exec python -m secret_santa.main
