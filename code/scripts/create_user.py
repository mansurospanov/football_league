"""Создание пользователя сайта с хэшем пароля.

    python -m scripts.create_user ЛОГИН ПАРОЛЬ РОЛЬ

Роль: admin, referee или viewer.
"""
import sys

from werkzeug.security import generate_password_hash

from app.db.connection import get_connection


def main(username, password, role):
    conn = get_connection()
    try:
        with conn, conn.cursor() as cur:
            cur.execute(
                """INSERT INTO users (username, password_hash, role) VALUES (%s, %s, %s)
                   ON CONFLICT (username)
                   DO UPDATE SET password_hash = EXCLUDED.password_hash, role = EXCLUDED.role""",
                (username, generate_password_hash(password), role))
        print("Пользователь сохранён:", username, role)
    finally:
        conn.close()


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[3] not in ("admin", "referee", "viewer"):
        print("Использование: python -m scripts.create_user ЛОГИН ПАРОЛЬ [admin|referee|viewer]")
    else:
        main(*sys.argv[1:4])
