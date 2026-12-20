"""Замер скорости запросов в тестовой базе (медиана из 30 запусков).

    python -m scripts.bench
"""
import statistics
import time

import psycopg2

from app.config import DB_CONFIG

TEST_DB = DB_CONFIG["dbname"] + "_test"
RUNS = 30

QUERIES = {
    "standings":    ("SELECT * FROM v_standings", None),
    "top_scorers":  ("SELECT * FROM v_top_scorers LIMIT 10", None),
    "tour_matches": ("SELECT * FROM matches WHERE tour = %s", (3,)),
    "team_matches": ("SELECT * FROM matches WHERE home_team_id = %s OR away_team_id = %s", (1, 1)),
    "player_goals": ("SELECT COUNT(*) FROM goals WHERE player_id = %s", (5,)),
    "match_goals":  ("SELECT * FROM goals WHERE match_id = %s", (10,)),
}


def main():
    conn = psycopg2.connect(**{**DB_CONFIG, "dbname": TEST_DB})
    try:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM goals")
        print(f"База {TEST_DB}, строк в goals: {cur.fetchone()[0]}")
        for name, (sql, params) in QUERIES.items():
            times = []
            for _ in range(RUNS):
                start = time.perf_counter()
                cur.execute(sql, params)
                cur.fetchall()
                times.append((time.perf_counter() - start) * 1000)
            print(f"  {name:<14} медиана {statistics.median(times):9.2f} мс")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
