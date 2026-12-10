import random

import psycopg2
from app.db.connection import get_connection

random.seed(7)

ASSIST_WEIGHT = {"DF": 1, "MF": 6, "FW": 3}


def main():
    conn = get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute("""ALTER TABLE goals
                               ADD COLUMN IF NOT EXISTS assist_player_id INTEGER
                               REFERENCES players(player_id) ON DELETE RESTRICT""")
                cur.execute("UPDATE goals SET assist_player_id = NULL")

                cur.execute("""SELECT goal_id, player_id, team_id FROM goals
                               WHERE is_own_goal = FALSE AND is_penalty = FALSE
                               ORDER BY goal_id""")
                goals = cur.fetchall()

                cur.execute("SELECT player_id, team_id, position FROM players WHERE position <> 'GK'")
                by_team = {}
                for player_id, team_id, position in cur.fetchall():
                    by_team.setdefault(team_id, []).append((player_id, position))

                count = 0
                for goal_id, scorer_id, team_id in goals:
                    if random.random() < 0.75:
                        pool = [p for p in by_team[team_id] if p[0] != scorer_id]
                        weights = [ASSIST_WEIGHT[pos] for _pid, pos in pool]
                        assist_id = random.choices(pool, weights=weights)[0][0]
                        cur.execute(
                            "UPDATE goals SET assist_player_id = %s WHERE goal_id = %s",
                            (assist_id, goal_id),
                        )
                        count += 1
        print(f"Передачи добавлены: {count} из {len(goals)} голов.")
    except psycopg2.Error as e:
        print("Ошибка:")
        print(e)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
