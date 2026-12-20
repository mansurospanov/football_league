"""Резервное копирование и проверка восстановления базы football_league.

Запуск из корня проекта:
    python -m scripts.pg_tools backup    - создать копию в папке backups/
    python -m scripts.pg_tools restore   - восстановить последнюю копию в тестовую базу
                                           и сравнить число строк с основной
"""
import datetime
import os
import pathlib
import subprocess
import sys

import psycopg2

from app.config import DB_CONFIG

HOST = DB_CONFIG["host"]
PORT = str(DB_CONFIG["port"])
USER = DB_CONFIG["user"]
PASSWORD = DB_CONFIG["password"]
DB = DB_CONFIG["dbname"]
TEST_DB = DB + "_test"

ENV = {**os.environ, "PGPASSWORD": PASSWORD}
CONN_ARGS = ["-h", HOST, "-p", PORT, "-U", USER]
BACKUPS = pathlib.Path(__file__).resolve().parent.parent / "backups"
TABLES = ["teams", "players", "player_stats", "matches", "goals", "cards", "users"]


def run(cmd):
    subprocess.run(cmd, check=True, env=ENV)


def backup():
    BACKUPS.mkdir(exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    target = BACKUPS / f"{DB}_{stamp}.dump"
    run(["pg_dump", *CONN_ARGS, "-Fc", "-f", str(target), DB])
    print("Копия создана:", target)


def count_rows(db_name):
    conn = psycopg2.connect(host=HOST, port=PORT, user=USER, password=PASSWORD, dbname=db_name)
    try:
        with conn.cursor() as cur:
            result = {}
            for table in TABLES:  # имена берутся из нашего списка, не от пользователя
                cur.execute(f'SELECT COUNT(*) FROM "{table}"')
                result[table] = cur.fetchone()[0]
            return result
    finally:
        conn.close()


def restore_check():
    dumps = sorted(BACKUPS.glob("*.dump"))
    if not dumps:
        print("Сначала создайте копию: python -m scripts.pg_tools backup")
        return
    latest = dumps[-1]
    print("Восстанавливаю из:", latest.name)
    run(["dropdb", *CONN_ARGS, "--if-exists", TEST_DB])
    run(["createdb", *CONN_ARGS, TEST_DB])
    run(["pg_restore", *CONN_ARGS, "--no-owner", "-d", TEST_DB, str(latest)])
    original, restored = count_rows(DB), count_rows(TEST_DB)
    print("Основная база:  ", original)
    print("Тестовая база:  ", restored)
    print("OK: данные совпадают." if original == restored else "!! РАСХОЖДЕНИЕ данных.")


if __name__ == "__main__":
    commands = {"backup": backup, "restore": restore_check}
    if len(sys.argv) != 2 or sys.argv[1] not in commands:
        print("Использование: python -m scripts.pg_tools [backup|restore]")
    else:
        commands[sys.argv[1]]()
