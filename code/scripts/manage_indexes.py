"""Создание и удаление индексов.

    python -m scripts.manage_indexes create test   - создать в тестовой базе
    python -m scripts.manage_indexes drop test     - удалить из тестовой базы
    python -m scripts.manage_indexes create main   - создать в основной базе
"""
import pathlib
import sys

import psycopg2

from app.config import DB_CONFIG

SQL_FILE = pathlib.Path(__file__).resolve().parent.parent / "app" / "db" / "sql" / "indexes.sql"
INDEXES = ["idx_matches_away", "idx_matches_status", "idx_goals_match", "idx_goals_player",
           "idx_goals_assist", "idx_goals_team", "idx_cards_match", "idx_cards_player"]


def main(action, target):
    dbname = DB_CONFIG["dbname"] + ("_test" if target == "test" else "")
    conn = psycopg2.connect(**{**DB_CONFIG, "dbname": dbname})
    try:
        with conn, conn.cursor() as cur:
            if action == "create":
                cur.execute(SQL_FILE.read_text(encoding="utf-8"))
                print(f"Индексы созданы в базе {dbname}.")
            else:
                for name in INDEXES:
                    cur.execute(f"DROP INDEX IF EXISTS {name}")  # имена из нашего списка
                cur.execute("ANALYZE")
                print(f"Индексы удалены из базы {dbname}.")
    finally:
        conn.close()


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] in ("create", "drop") and sys.argv[2] in ("test", "main"):
        main(sys.argv[1], sys.argv[2])
    else:
        print("Использование: python -m scripts.manage_indexes [create|drop] [test|main]")
