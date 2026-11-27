
"""Резервная копия БД AITaskManager (pg_dump).

Использует настройки PostgreSQL из .env:
DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD.

Использование:
    python backup_db.py
    python backup_db.py --docker-image postgres:16
    python backup_db.py --dry-run
"""

import argparse
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

from dotenv import load_dotenv

# Загружаем .env из папки проекта
load_dotenv(Path(__file__).parent / "backend" / ".env")

ap = argparse.ArgumentParser()
ap.add_argument(
    "--docker-image",
    help="Запустить pg_dump из Docker (например, postgres:16)"
)
ap.add_argument(
    "--dry-run",
    action="store_true",
    help="Только показать команду без создания копии"
)
a = ap.parse_args()

# Получаем параметры подключения
host = os.getenv("DB_HOST", "localhost")
port = os.getenv("DB_PORT", "5432")
database = os.getenv("DB_NAME")
user = os.getenv("DB_USER")
password = os.getenv("DB_PASSWORD")

if not all([database, user, password]):
    sys.exit("Ошибка: проверьте DB_NAME, DB_USER и DB_PASSWORD в .env")

# Имя файла резервной копии
out = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.sql"

# Формируем команду pg_dump
if a.docker_image:
    # Docker-контейнер подключается к PostgreSQL на хост-компьютере
    docker_host = "host.docker.internal" if host in ("localhost", "127.0.0.1") else host

    cmd = [
        "docker", "run", "--rm",
        "-e", "PGPASSWORD",
        a.docker_image,
        "pg_dump",
        "-h", docker_host,
        "-p", port,
        "-U", user,
        "-d", database,
        "--no-owner",
        "--no-privileges"
    ]
    env = os.environ.copy()
    env["PGPASSWORD"] = password
else:
    cmd = [
        "pg_dump",
        "-h", host,
        "-p", port,
        "-U", user,
        "-d", database,
        "--no-owner",
        "--no-privileges",
        "-f", out
    ]
    env = os.environ.copy()
    env["PGPASSWORD"] = password

print("Команда:", " ".join(
    "<PASSWORD>" if x == password else x for x in cmd
))

if a.dry_run:
    sys.exit(0)

try:
    if a.docker_image:
        with open(out, "wb") as backup_file:
            result = subprocess.run(
                cmd,
                stdout=backup_file,
                stderr=subprocess.PIPE,
                env=env
            )
    else:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            env=env
        )

    if result.returncode != 0:
        Path(out).unlink(missing_ok=True)
        error = result.stderr.decode(errors="replace") if isinstance(
            result.stderr, bytes
        ) else result.stderr
        sys.exit(f"Ошибка pg_dump: {error}")

    size = os.path.getsize(out)

    if size == 0:
        Path(out).unlink(missing_ok=True)
        sys.exit("Ошибка: создан пустой файл резервной копии.")

    print(f"Резервная копия сохранена: {out} ({size} байт)")

except FileNotFoundError as error:
    sys.exit(f"Не найдена необходимая программа: {error}")

except Exception as error:
    sys.exit(f"Ошибка создания резервной копии: {error}")