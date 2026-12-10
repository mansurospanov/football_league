import psycopg2

from app.config import ROLE_PASSWORDS
from app.db.connection import get_connection
from app.db.runner import run_sql_file


def create_or_update_role(cur, role, password):
    cur.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", (role,))
    if cur.fetchone() is None:
        cur.execute(f"CREATE ROLE {role} LOGIN PASSWORD %s", (password,))
    else:
        cur.execute(f"ALTER ROLE {role} PASSWORD %s", (password,))


def create_roles():
    conn = get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                for role, password in ROLE_PASSWORDS.items():
                    create_or_update_role(cur, role, password)
    finally:
        conn.close()


def main():
    try:
        create_roles()
        run_sql_file("privileges.sql")
    except psycopg2.Error as error:
        print("Ошибка при настройке ролей:")
        print(error)
        return
    print("Роли и права настроены.")


if __name__ == "__main__":
    main()