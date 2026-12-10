import psycopg2
from app.db.connection import get_connection

TABLES = ["teams", "players", "matches", "goals", "cards", "users"]


def main():
    conn = get_connection()
    cur = conn.cursor()

    print("1) Таблицы и число строк:")
    for t in TABLES:
        cur.execute(f"SELECT COUNT(*) FROM {t}")
        print(f"   {t:<8} {cur.fetchone()[0]} строк")

    print("\n2) Внешние ключи (FOREIGN KEY):")
    cur.execute("""
        SELECT conrelid::regclass AS from_table,
               pg_get_constraintdef(oid) AS definition
          FROM pg_constraint
         WHERE contype = 'f' AND connamespace = 'public'::regnamespace
         ORDER BY 1, 2
    """)
    for from_table, definition in cur.fetchall():
        print(f"   {from_table}: {definition}")

    print("\n3) Проверка связей: вставляем данные и пробуем нарушить правила.")
    try:
        cur.execute("INSERT INTO teams (name, city) VALUES (%s, %s) RETURNING team_id",
                    ("Тестовая команда", "Астана"))
        team_id = cur.fetchone()[0]
        cur.execute("""INSERT INTO players (team_id, full_name, position, shirt_number)
                       VALUES (%s, %s, %s, %s)""", (team_id, "Тестов Игрок", "FW", 9))
        print("   OK: команда и игрок добавлены, связь работает.")

        cur.execute("SAVEPOINT before_error")
        try:
            cur.execute("""INSERT INTO players (team_id, full_name, position, shirt_number)
                           VALUES (%s, %s, %s, %s)""", (999999, "Призрак", "DF", 5))
            print("   !! игрок с несуществующей командой добавился — связь не работает")
        except psycopg2.errors.ForeignKeyViolation:
            print("   OK: игрока в несуществующую команду база не пустила (FOREIGN KEY).")
            cur.execute("ROLLBACK TO SAVEPOINT before_error")

        try:
            cur.execute("""INSERT INTO players (team_id, full_name, position, shirt_number)
                           VALUES (%s, %s, %s, %s)""", (team_id, "Дубль Номер", "MF", 9))
            print("   !! два игрока с номером 9 в одной команде — ограничение не работает")
        except psycopg2.errors.UniqueViolation:
            print("   OK: второго игрока с номером 9 в той же команде база не пустила (UNIQUE).")
            cur.execute("ROLLBACK TO SAVEPOINT before_error")
    finally:
        conn.rollback()                    # тестовые данные не сохраняем
        conn.close()
    print("\nТестовые данные откатены, таблицы остались пустыми.")


if __name__ == "__main__":
    main()
