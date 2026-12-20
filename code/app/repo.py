"""Все SELECT-запросы сайта в одном месте (слой доступа к данным).

Читаем под ролью league_viewer: ей доступны только команды, игроки, матчи
и представления (см. privileges.sql). Значения всегда передаются параметрами (%s),
поэтому SQL-инъекция невозможна.
"""
from app.db.pool import cursor

POS_ORDER = "CASE position WHEN 'GK' THEN 1 WHEN 'DF' THEN 2 WHEN 'MF' THEN 3 ELSE 4 END"


def _all(sql, params=None, role="viewer"):
    with cursor(role) as cur:
        cur.execute(sql, params)
        return cur.fetchall()


def _one(sql, params=None, role="viewer"):
    with cursor(role) as cur:
        cur.execute(sql, params)
        return cur.fetchone()


# ---------- турнир ----------

def standings():
    return _all("""SELECT s.*, t.color
                     FROM v_standings s JOIN teams t ON t.team_id = s.team_id
                    ORDER BY s.points DESC, s.goal_diff DESC, s.goals_for DESC, s.team""")


def top_scorers(limit=20):
    return _all("""SELECT * FROM v_top_scorers
                   ORDER BY goals DESC, assists DESC, player LIMIT %s""", (limit,))


def season_info():
    row = _one("""SELECT MAX(tour) FILTER (WHERE status = 'finished')  AS current_tour,
                         MAX(tour)                                    AS total_tours,
                         COUNT(*) FILTER (WHERE status = 'finished')  AS finished,
                         COUNT(*)                                     AS total,
                         COALESCE(SUM(home_score + away_score)
                                  FILTER (WHERE status = 'finished'), 0) AS goals
                    FROM v_matches""")
    return row


# ---------- матчи ----------

def matches(tour):
    return _all("SELECT * FROM v_matches WHERE tour = %s ORDER BY kickoff_at, match_id", (tour,))


def upcoming_matches(limit=6):
    return _all("""SELECT * FROM v_matches WHERE status = 'scheduled'
                   ORDER BY kickoff_at, match_id LIMIT %s""", (limit,))


def match(match_id):
    return _one("SELECT * FROM v_matches WHERE match_id = %s", (match_id,))


def match_events(match_id):
    return _all("""SELECT * FROM v_match_events WHERE match_id = %s
                   ORDER BY minute, kind DESC, event_id""", (match_id,))


def match_squads(home_team_id, away_team_id):
    return _all("""SELECT player_id, full_name, team_id, position, shirt_number
                     FROM players WHERE team_id IN (%s, %s)
                    ORDER BY team_id, shirt_number""", (home_team_id, away_team_id))


# ---------- команды ----------

def teams():
    return _all("""SELECT t.team_id, t.name, t.city, t.stadium, t.founded_year, t.color,
                          s.played, s.points
                     FROM teams t JOIN v_standings s ON s.team_id = t.team_id
                    ORDER BY t.name""")


def team_options():
    return _all("SELECT team_id, name FROM teams ORDER BY name")


def team(team_id):
    return _one("""SELECT team_id, name, city, stadium, founded_year, color
                     FROM teams WHERE team_id = %s""", (team_id,))


def team_squad(team_id):
    return _all(f"""SELECT player_id, full_name, position, shirt_number, age, overall, potential
                      FROM v_players WHERE team_id = %s
                     ORDER BY {POS_ORDER}, overall DESC""", (team_id,))


def team_matches(team_id):
    return _all("""SELECT * FROM v_matches
                    WHERE home_team_id = %s OR away_team_id = %s
                    ORDER BY kickoff_at""", (team_id, team_id))


# ---------- игроки ----------

def _like(q):
    safe = q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{safe}%"


_PLAYER_FILTER = """(%(team)s::int IS NULL OR team_id = %(team)s)
                AND (%(pos)s::text IS NULL OR position = %(pos)s)
                AND (%(q)s::text IS NULL OR full_name ILIKE %(pattern)s)"""


def _filters(team_id, position, q):
    return {"team": team_id, "pos": position or None, "q": q or None,
            "pattern": _like(q) if q else None}


def players_count(team_id=None, position=None, q=None):
    row = _one(f"SELECT COUNT(*) AS n FROM v_players WHERE {_PLAYER_FILTER}",
               _filters(team_id, position, q))
    return row["n"]


def players(team_id=None, position=None, q=None, page=1, per_page=24):
    params = _filters(team_id, position, q)
    params.update(limit=per_page, offset=(page - 1) * per_page)
    return _all(f"""SELECT player_id, full_name, team_id, team, team_color, position,
                           shirt_number, age, overall, potential
                      FROM v_players WHERE {_PLAYER_FILTER}
                     ORDER BY overall DESC, full_name
                     LIMIT %(limit)s OFFSET %(offset)s""", params)


def player_card(player_id):
    return _one("""SELECT v.player_id, v.full_name, v.team_id, v.team, v.team_color, v.position,
                          v.shirt_number, v.nationality, v.birth_date, v.age,
                          v.pace, v.shooting, v.passing, v.dribbling, v.defending, v.physical,
                          v.potential, v.overall,
                          s.goals, s.assists, s.yellow_cards, s.red_cards
                     FROM v_players v JOIN v_player_season s ON s.player_id = v.player_id
                    WHERE v.player_id = %s""", (player_id,))
