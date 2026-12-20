"""Все изменения данных: гол, карточка, статус матча, пользователи.

Каждое действие выполняется в одной транзакции: либо сохраняется всё сразу
(например, гол и новый счёт матча), либо ничего. Поэтому счёт в таблице matches
всегда совпадает с числом голов в таблице goals (это проверяет check_week2).
"""
import re

import psycopg2.errors
from werkzeug.security import generate_password_hash

from app.db.pool import cursor

CARD_TYPES = ("yellow", "red")
SITE_ROLES = ("admin", "referee", "viewer")
USERNAME_RE = re.compile(r"^[A-Za-z0-9_]{3,40}$")
TABLES = ["teams", "players", "player_stats", "matches", "goals", "cards", "users"]


class ActionError(Exception):
    """Понятная пользователю причина, почему действие не выполнено."""


# ---------- судья ----------

def _match_teams(cur, match_id):
    cur.execute("SELECT home_team_id, away_team_id FROM matches WHERE match_id = %s", (match_id,))
    row = cur.fetchone()
    if not row:
        raise ActionError("Матч не найден.")
    return row["home_team_id"], row["away_team_id"]


def _player_team(cur, player_id):
    cur.execute("SELECT team_id FROM players WHERE player_id = %s", (player_id,))
    row = cur.fetchone()
    return row["team_id"] if row else None


def add_goal(role, match_id, player_id, minute, is_penalty=False, is_own_goal=False, assist_id=None):
    if not 1 <= minute <= 130:
        raise ActionError("Минута должна быть от 1 до 130.")
    with cursor(role, commit=True) as cur:
        home, away = _match_teams(cur, match_id)
        scorer_team = _player_team(cur, player_id)
        if scorer_team not in (home, away):
            raise ActionError("Этот игрок не играет в данном матче.")
        # при автоголе гол засчитывается команде соперника
        credited = (away if scorer_team == home else home) if is_own_goal else scorer_team
        if is_own_goal or is_penalty:
            assist_id = None
        if assist_id:
            if assist_id == player_id or _player_team(cur, assist_id) != scorer_team:
                raise ActionError("Автор передачи должен быть другим игроком из той же команды.")
        cur.execute("""INSERT INTO goals (match_id, player_id, team_id, minute,
                                          is_penalty, is_own_goal, assist_player_id)
                       VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                    (match_id, player_id, credited, minute, is_penalty, is_own_goal, assist_id))
        cur.execute("""UPDATE matches
                          SET home_score = COALESCE(home_score, 0) + %s,
                              away_score = COALESCE(away_score, 0) + %s
                        WHERE match_id = %s""",
                    (int(credited == home), int(credited == away), match_id))


def add_card(role, match_id, player_id, minute, card_type):
    if not 1 <= minute <= 130:
        raise ActionError("Минута должна быть от 1 до 130.")
    if card_type not in CARD_TYPES:
        raise ActionError("Неизвестный тип карточки.")
    with cursor(role, commit=True) as cur:
        home, away = _match_teams(cur, match_id)
        if _player_team(cur, player_id) not in (home, away):
            raise ActionError("Этот игрок не играет в данном матче.")
        cur.execute("""INSERT INTO cards (match_id, player_id, minute, card_type)
                       VALUES (%s, %s, %s, %s)""", (match_id, player_id, minute, card_type))


def set_status(role, match_id, finished):
    with cursor(role, commit=True) as cur:
        _match_teams(cur, match_id)
        if finished:
            cur.execute("""UPDATE matches
                              SET status = 'finished',
                                  home_score = COALESCE(home_score, 0),
                                  away_score = COALESCE(away_score, 0)
                            WHERE match_id = %s""", (match_id,))
        else:
            cur.execute("UPDATE matches SET status = 'scheduled' WHERE match_id = %s", (match_id,))
            # если в матче не было событий, счёт снова пустой (матч не начинался)
            cur.execute("""UPDATE matches SET home_score = NULL, away_score = NULL
                            WHERE match_id = %s
                              AND NOT EXISTS (SELECT 1 FROM goals WHERE match_id = %s)""",
                        (match_id, match_id))


# ---------- админ: удаление событий ----------

def delete_goal(match_id, goal_id):
    with cursor("admin", commit=True) as cur:
        cur.execute("SELECT team_id FROM goals WHERE goal_id = %s AND match_id = %s", (goal_id, match_id))
        goal = cur.fetchone()
        if not goal:
            raise ActionError("Гол не найден.")
        home, _away = _match_teams(cur, match_id)
        cur.execute("DELETE FROM goals WHERE goal_id = %s", (goal_id,))
        cur.execute("""UPDATE matches
                          SET home_score = GREATEST(COALESCE(home_score, 0) - %s, 0),
                              away_score = GREATEST(COALESCE(away_score, 0) - %s, 0)
                        WHERE match_id = %s""",
                    (int(goal["team_id"] == home), int(goal["team_id"] != home), match_id))
        # у неначатого матча без событий счёт снова пустой
        cur.execute("""UPDATE matches SET home_score = NULL, away_score = NULL
                        WHERE match_id = %s AND status = 'scheduled'
                          AND NOT EXISTS (SELECT 1 FROM goals WHERE match_id = %s)""",
                    (match_id, match_id))


def delete_card(match_id, card_id):
    with cursor("admin", commit=True) as cur:
        cur.execute("DELETE FROM cards WHERE card_id = %s AND match_id = %s", (card_id, match_id))


# ---------- админ: пользователи ----------

def list_users():
    with cursor("admin") as cur:
        cur.execute("SELECT user_id, username, role, created_at FROM users ORDER BY user_id")
        return cur.fetchall()


def create_user(username, password, role):
    if not USERNAME_RE.match(username):
        raise ActionError("Логин: от 3 до 40 символов, только латинские буквы, цифры и _.")
    if len(password) < 6:
        raise ActionError("Пароль должен быть не короче 6 символов.")
    if role not in SITE_ROLES:
        raise ActionError("Неизвестная роль.")
    try:
        with cursor("admin", commit=True) as cur:
            cur.execute("INSERT INTO users (username, password_hash, role) VALUES (%s, %s, %s)",
                        (username, generate_password_hash(password), role))
    except psycopg2.errors.UniqueViolation:
        raise ActionError("Пользователь с таким логином уже есть.")


def delete_user(user_id, current_user_id):
    if user_id == current_user_id:
        raise ActionError("Нельзя удалить самого себя.")
    with cursor("admin", commit=True) as cur:
        cur.execute("DELETE FROM users WHERE user_id = %s", (user_id,))


def table_counts():
    counts = []
    with cursor("admin") as cur:
        for table in TABLES:  # имена берутся из нашего списка, не от пользователя
            cur.execute(f"SELECT COUNT(*) AS n FROM {table}")
            counts.append((table, cur.fetchone()["n"]))
    return counts
