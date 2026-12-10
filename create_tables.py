from pathlib import Path

import psycopg2
from app.db.connection import get_connection

SCHEMA_FILE = Path(__file__).parent / "sql" / "schema.sql"


def main():
    sql_text = SCHEMA_FILE.read_text(encoding="utf-8")
    conn = get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(sql_text)
        print("Таблицы созданы.")
    except psycopg2.Error as e:
        print("Ошибка при создании таблиц:")
        print(e)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
