"""Подготовка базы к запуску сайта. Запускается один раз (можно повторять без вреда):

    python -m scripts.setup_site

Что делает:
  1. пересоздаёт представления (views.sql): добавляются v_matches, v_match_events, v_player_season;
  2. заново выдаёт права ролям (privileges.sql), чтобы зритель видел новые представления;
  3. создаёт три демо-пользователя для входа на сайт (пароли ниже, смените при желании).
"""
import psycopg2
from werkzeug.security import generate_password_hash

from app.db.connection import get_connection
from app.db.runner import run_sql_file
from scripts import create_roles

# логин, пароль, роль: только для демонстрации на своём компьютере
DEMO_USERS = [
    ("admin", "admin2026", "admin"),
    ("referee", "referee2026", "referee"),
    ("viewer", "viewer2026", "viewer"),
]


def create_demo_users():
    conn = get_connection()
    try:
        with conn, conn.cursor() as cur:
            for username, password, role in DEMO_USERS:
                cur.execute(
                    """INSERT INTO users (username, password_hash, role)
                       VALUES (%s, %s, %s)
                       ON CONFLICT (username)
                       DO UPDATE SET password_hash = EXCLUDED.password_hash, role = EXCLUDED.role""",
                    (username, generate_password_hash(password), role))
    finally:
        conn.close()


def main():
    try:
        run_sql_file("views.sql")
        print("Представления обновлены.")
        create_roles.main()
        create_demo_users()
    except psycopg2.Error as error:
        print("Ошибка при подготовке базы:")
        print(error)
        return
    print("Демо-пользователи готовы:")
    for username, password, role in DEMO_USERS:
        print(f"   {username:<8} пароль {password:<12} роль {role}")


if __name__ == "__main__":
    main()
