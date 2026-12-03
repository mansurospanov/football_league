from pathlib import Path

import psycopg2
from db import get_connection

VIEWS_FILE = Path(__file__).parent / "sql" / "views.sql"


def main():
    sql_text = VIEWS_FILE.read_text(encoding="utf-8")
    conn = get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(sql_text)
        print("Представления созданы.")
    except psycopg2.Error as e:
        print("Ошибка при создании представлений:")
        print(e)
    finally:
        conn.close()


main()