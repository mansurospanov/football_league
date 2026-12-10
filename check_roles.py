import psycopg2

from app.config import ROLE_ADMIN, ROLE_REFEREE, ROLE_VIEWER
from app.db.connection import get_connection_as

TESTS = [
    (ROLE_VIEWER, "читать v_standings", "SELECT * FROM v_standings"),
    (ROLE_VIEWER, "читать players", "SELECT * FROM players"),
    (ROLE_VIEWER, "читать users", "SELECT * FROM users"),
    (ROLE_VIEWER, "добавить команду",
     "INSERT INTO teams (name, city) VALUES ('Тест', 'Тест')"),
    (ROLE_REFEREE, "читать matches", "SELECT * FROM matches"),
    (ROLE_REFEREE, "читать users", "SELECT * FROM users"),
    (ROLE_REFEREE, "добавить карточку",
     "INSERT INTO cards (match_id, player_id, minute, card_type) "
     "SELECT (SELECT MIN(match_id) FROM matches), (SELECT MIN(player_id) FROM players), 10, 'yellow'"),
    (ROLE_REFEREE, "менять счёт матча",
     "UPDATE matches SET home_score = home_score WHERE match_id = 1"),
    (ROLE_REFEREE, "менять тур матча",
     "UPDATE matches SET tour = tour WHERE match_id = 1"),
    (ROLE_REFEREE, "удалить гол", "DELETE FROM goals WHERE goal_id = 1"),
    (ROLE_ADMIN, "читать users", "SELECT * FROM users"),
    (ROLE_ADMIN, "удалить карточку", "DELETE FROM cards WHERE card_id = 1"),
]


def attempt(role, sql):
    conn = get_connection_as(role)
    try:
        with conn.cursor() as cur:
            cur.execute(sql)
        return "разрешено"
    except psycopg2.errors.InsufficientPrivilege:
        return "ЗАПРЕЩЕНО"
    except psycopg2.Error as error:
        return f"ошибка: {error}"
    finally:
        conn.rollback()
        conn.close()


def main():
    print("Проверка прав (все изменения откатываются):")
    for role, description, sql in TESTS:
        result = attempt(role, sql)
        print(f"   {role:<16}{description:<22}{result}")


if __name__ == "__main__":
    main()