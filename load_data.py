import psycopg2
from app.db.connection import get_connection
from scripts import seed_data


def load_teams(cur):
    team_ids = []
    for name, city, stadium, year, color in seed_data.TEAMS:
        cur.execute(
            """INSERT INTO teams (name, city, stadium, founded_year, color)
               VALUES (%s, %s, %s, %s, %s)
               RETURNING team_id""",
            (name, city, stadium, year, color),
        )
        team_ids.append(cur.fetchone()[0])
    return team_ids


def load_players(cur, team_ids):
    players_by_team = {}
    for team_id in team_ids:
        players_by_team[team_id] = []
        for full_name, position, number, birth in seed_data.generate_squad():
            cur.execute(
                """INSERT INTO players (team_id, full_name, position, shirt_number, birth_date)
                   VALUES (%s, %s, %s, %s, %s)
                   RETURNING player_id""",
                (team_id, full_name, position, number, birth),
            )
            players_by_team[team_id].append((cur.fetchone()[0], position))
    return players_by_team


def load_matches(cur, team_ids, players_by_team):
    goals_rows, cards_rows = [], []
    for match in seed_data.generate_schedule(team_ids):
        tour, kickoff, home, away, home_score, away_score, status = match
        cur.execute(
            """INSERT INTO matches
                   (tour, kickoff_at, home_team_id, away_team_id, home_score, away_score, status)
               VALUES (%s, %s, %s, %s, %s, %s, %s)
               RETURNING match_id""",
            (tour, kickoff, home, away, home_score, away_score, status),
        )
        match_id = cur.fetchone()[0]

        if status == "finished":
            goals, cards = seed_data.generate_events(match, players_by_team)
            goals_rows += [(match_id, *g) for g in goals]
            cards_rows += [(match_id, *c) for c in cards]

    cur.executemany(
        """INSERT INTO goals (match_id, player_id, team_id, minute, is_penalty, is_own_goal)
           VALUES (%s, %s, %s, %s, %s, %s)""",
        goals_rows,
    )
    cur.executemany(
        """INSERT INTO cards (match_id, player_id, minute, card_type)
           VALUES (%s, %s, %s, %s)""",
        cards_rows,
    )
    return len(goals_rows), len(cards_rows)


def main():
    conn = get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute("SELECT COUNT(*) FROM teams")
                if cur.fetchone()[0] > 0:
                    print("Данные уже загружены, второй раз не грузим.")
                    return
                team_ids = load_teams(cur)
                players_by_team = load_players(cur, team_ids)
                n_goals, n_cards = load_matches(cur, team_ids, players_by_team)
        print(f"Загружено: команд {len(team_ids)}, голов {n_goals}, карточек {n_cards}.")
    except psycopg2.Error as e:
        print("Ошибка при загрузке данных:")
        print(e)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
