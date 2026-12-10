from pathlib import Path

from app.db.connection import get_connection

SQL_DIR = Path(__file__).parent / "sql"


def run_sql_file(file_name):
    sql_text = (SQL_DIR / file_name).read_text(encoding="utf-8")
    conn = get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(sql_text)
    finally:
        conn.close()