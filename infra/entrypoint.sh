#!/bin/sh
set -e

# alembic -c migrations/alembic.ini upgrade head

exec gunicorn -c infra/gunicorn.conf.py app.main:app
