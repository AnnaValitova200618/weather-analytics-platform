#!/bin/bash
set -euo pipefail
superset db upgrade
superset init
python /app/pythonpath/bootstrap.py
exec gunicorn --bind 0.0.0.0:8088 --workers 1 --threads 4 --timeout 120 'superset.app:create_app()'
