import psycopg2

from app.db.runner import run_sql_file


def main():
    try:
        run_sql_file("schema.sql")
        print("Таблицы созданы.")
    except psycopg2.Error as e:
        print("Ошибка при создании таблиц:")
        print(e)


if __name__ == "__main__":
    main()