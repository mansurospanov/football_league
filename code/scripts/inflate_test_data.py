"""Увеличивает таблицу goals ТОЛЬКО в тестовой базе, чтобы разница от индексов была видна.
Данные вставляются порциями, чтобы не упереться в память.

    python -m scripts.inflate_test_data        - размножить голы в 1000 раз
    python -m scripts.inflate_test_data 500    - размножить в 500 раз

Запускать нужно один раз. Чтобы начать заново: python -m scripts.pg_tools restore
"""
import sys

import psycopg2

from app.config import DB_CONFIG

TEST_DB = DB_CONFIG["dbname"] + "_test"
BATCH = 50  # сколько копий исходных голов вставляем за одну команду


def main(factor):
    conn = psycopg2.connect(**{**DB_CONFIG, "dbname": TEST_DB})
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*), COALESCE(MAX(goal_id), 0) FROM goals")
            count, base_max = cur.fetchone()
            if count > 1000:
                print(f"В goals уже {count} строк: данные увеличены. "
                      "Чтобы начать заново, выполните: python -m scripts.pg_tools restore")
                return
            done = 0
            while done < factor:
                step = min(BATCH, factor - done)
                cur.execute("""
                    INSERT INTO goals (match_id, player_id, team_id, minute,
                                       is_penalty, is_own_goal, assist_player_id)
                    SELECT g.match_id, g.player_id, g.team_id, g.minute,
                           g.is_penalty, g.is_own_goal, g.assist_player_id
                      FROM goals g CROSS JOIN generate_series(1, %s)
                     WHERE g.goal_id <= %s""", (step, base_max))
                conn.commit()
                done += step
                print(f"  вставлено копий: {done} из {factor}")
            cur.execute("SELECT COUNT(*) FROM goals")
            total = cur.fetchone()[0]
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute("ANALYZE")
        print(f"Готово. В {TEST_DB} теперь {total} строк в goals.")
    finally:
        conn.close()


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 1000)