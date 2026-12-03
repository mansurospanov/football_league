import psycopg2
from db import get_connection


def main():
    try:
        conn = get_connection()
    except psycopg2.OperationalError as e:
        print("Не удалось подключиться к базе:")
        print(e)
        return

    with conn:
        with conn.cursor() as cur:
            cur.execute("SELECT version();")
            print("Сервер:", cur.fetchone()[0])

            cur.execute("SELECT current_database(), current_user, current_setting('server_encoding');")
            db_name, user, encoding = cur.fetchone()
            print(f"База: {db_name}, пользователь: {user}, кодировка: {encoding}")

    conn.close()
    print("Подключение работает!")


main()