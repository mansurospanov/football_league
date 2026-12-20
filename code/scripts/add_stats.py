import random

from app.db.connection import get_connection

random.seed(11)

# скорость, удар, пас, дриблинг, защита, физика
BONUS = {
    "FW": (8, 10, -4, 6, -22, 0),
    "MF": (0, -2, 10, 8, -8, -4),
    "DF": (-2, -18, -2, -10, 12, 10),
    "GK": (-6, -30, -4, -25, 14, 8),
}


def clamp(x):
    return max(30, min(94, round(x)))


def main():
    conn = get_connection()
    try:
        with conn, conn.cursor() as cur:
            cur.execute("DELETE FROM player_stats")
            cur.execute("SELECT player_id, team_id, position FROM players")
            strength, rows = {}, []
            for player_id, team_id, position in cur.fetchall():
                base = strength.setdefault(team_id, random.uniform(60, 74))
                stats = [clamp(base + b + random.uniform(-7, 7)) for b in BONUS[position]]
                rows.append((player_id, *stats, 99))  # потенциал уточним ниже
            cur.executemany(
                """INSERT INTO player_stats
                   (player_id, pace, shooting, passing, dribbling, defending, physical, potential)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""", rows)
            cur.execute("""
                UPDATE player_stats s
                   SET potential = LEAST(99, v.overall + CASE
                         WHEN v.age < 23 THEN 3 + floor(random() * 8)::int
                         WHEN v.age < 28 THEN floor(random() * 3)::int
                         ELSE 0 END)
                  FROM v_players v
                 WHERE v.player_id = s.player_id""")
        print(f"Характеристики добавлены: {len(rows)} игроков.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
