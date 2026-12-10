from app.db.connection import get_connection


def find_unsafe(cur, name):
    query = f"SELECT full_name, position FROM players WHERE full_name = '{name}'"
    cur.execute(query)
    return cur.fetchall()


def find_safe(cur, name):
    cur.execute("SELECT full_name, position FROM players WHERE full_name = %s", (name,))
    return cur.fetchall()


def main():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT full_name FROM players LIMIT 1")
    normal_name = cur.fetchone()[0]
    attack = "x' OR '1'='1"

    print("Обычный ввод:        ", len(find_unsafe(cur, normal_name)), "строк(а)")
    print("Атака, ПЛОХОЙ код:   ", len(find_unsafe(cur, attack)), "строк")
    print("Атака, ХОРОШИЙ код:  ", len(find_safe(cur, attack)), "строк")

    conn.close()


if __name__ == "__main__":
    main()
