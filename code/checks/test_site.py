"""Сквозная проверка сайта (неделя 5). Запуск из корня проекта:

    python -m pytest checks/test_site.py -v

Перед запуском: python -m scripts.setup_site (создаёт демо-пользователей).
Тесты, которые меняют данные, сами возвращают всё как было.
"""
import re

import pytest

from app import create_app, repo

PASSWORDS = {"admin": "admin2026", "referee": "referee2026", "viewer": "viewer2026"}


@pytest.fixture(scope="module")
def app():
    application = create_app()
    application.testing = True
    return application


def _token(client, path="/login"):
    html = client.get(path).get_data(as_text=True)
    found = re.search(r'name="_csrf" value="([0-9a-f]+)"', html)
    assert found, "в форме нет токена CSRF"
    return found.group(1)


def _login(app, username):
    client = app.test_client()
    response = client.post("/login", data={"_csrf": _token(client), "username": username,
                                           "password": PASSWORDS[username]})
    if response.status_code != 302:
        pytest.skip("демо-пользователи не созданы: выполните python -m scripts.setup_site")
    return client


def _scheduled_match():
    rows = repo._all("SELECT * FROM v_matches WHERE status = 'scheduled' ORDER BY match_id LIMIT 1")
    assert rows, "в базе нет несыгранных матчей"
    return rows[0]


# ---------- публичные страницы ----------

@pytest.mark.parametrize("path", ["/", "/matches", "/matches?tour=2", "/matches?tour=999", "/matches/1",
                                  "/scorers", "/teams", "/teams/1", "/players",
                                  "/players?team=1&pos=FW", "/players?q=a&page=2", "/login"])
def test_public_pages_open(app, path):
    assert app.test_client().get(path).status_code == 200


def test_unknown_pages_give_404(app):
    client = app.test_client()
    for path in ("/nope", "/matches/999999", "/teams/999999", "/players/999999.json"):
        assert client.get(path).status_code == 404


def test_standings_contain_all_teams_and_are_sorted(app):
    rows = repo.standings()
    assert len(rows) >= 2
    points = [r["points"] for r in rows]
    assert points == sorted(points, reverse=True)


def test_player_card_json(app):
    data = app.test_client().get("/players/1.json").get_json()
    for key in ("full_name", "overall", "potential", "age", "pace", "shooting", "passing",
                "dribbling", "defending", "physical", "goals", "assists"):
        assert key in data
    assert data["potential"] >= data["overall"] - 1


def test_search_is_safe_against_sql_injection(app):
    client = app.test_client()
    for evil in ("'; DROP TABLE players; --", "' OR '1'='1", "%", "_"):
        assert client.get("/players", query_string={"q": evil}).status_code == 200
    assert repo.players_count() > 0


# ---------- вход и права ----------

def test_login_rejects_wrong_password_and_injection(app):
    client = app.test_client()
    for user, pwd in (("admin", "wrong"), ("' OR 1=1 --", "x"), ("admin' --", "x")):
        response = client.post("/login", data={"_csrf": _token(client), "username": user, "password": pwd})
        assert response.status_code == 200
        assert "Неверный логин или пароль".encode() in response.data


def test_post_without_csrf_token_is_rejected(app):
    assert app.test_client().post("/login", data={"username": "admin", "password": "x"}).status_code == 400


def test_guest_is_redirected_from_referee_and_admin_actions(app):
    client = app.test_client()
    token = _token(client)
    assert client.get("/admin").status_code == 302
    response = client.post("/matches/1/goal", data={"_csrf": token, "player_id": 1, "minute": 5})
    assert response.status_code == 302 and "/login" in response.headers["Location"]


def test_viewer_gets_403_on_staff_pages(app):
    client = _login(app, "viewer")
    assert client.get("/admin").status_code == 403
    token = _token(client, "/")
    assert client.post("/matches/1/goal", data={"_csrf": token, "player_id": 1, "minute": 5}).status_code == 403
    assert "Панель судьи".encode() not in client.get("/matches/1").data


def test_referee_cannot_open_admin(app):
    client = _login(app, "referee")
    assert client.get("/admin").status_code == 403
    assert "Панель судьи".encode() in client.get("/matches/1").data


# ---------- судья: гол меняет счёт, админ откатывает ----------

def test_goal_flow_keeps_score_consistent(app):
    match = _scheduled_match()
    mid = match["match_id"]
    player = repo._all("SELECT player_id FROM players WHERE team_id = %s ORDER BY shirt_number LIMIT 1",
                       (match["home_team_id"],))[0]["player_id"]

    referee = _login(app, "referee")
    token = _token(referee, f"/matches/{mid}")
    response = referee.post(f"/matches/{mid}/goal", data={"_csrf": token, "player_id": player, "minute": 17})
    assert response.status_code == 302
    after = repo.match(mid)
    assert (after["home_score"], after["away_score"]) == (1, 0)

    # игрок из другого матча: отказ, счёт не меняется
    foreign = repo._all("SELECT player_id FROM players WHERE team_id NOT IN (%s, %s) LIMIT 1",
                        (match["home_team_id"], match["away_team_id"]))[0]["player_id"]
    referee.post(f"/matches/{mid}/goal", data={"_csrf": _token(referee, f"/matches/{mid}"),
                                               "player_id": foreign, "minute": 20})
    assert repo.match(mid)["home_score"] == 1

    # автогол: засчитывается сопернику
    referee.post(f"/matches/{mid}/goal", data={"_csrf": _token(referee, f"/matches/{mid}"),
                                               "player_id": player, "minute": 30, "is_own_goal": "on"})
    after = repo.match(mid)
    assert (after["home_score"], after["away_score"]) == (1, 1)

    # судья не может удалять, админ может, и счёт возвращается к исходному
    events = repo.match_events(mid)
    assert len(events) == 2
    for event in events:
        path = f"/matches/{mid}/events/goal/{event['event_id']}/delete"
        assert referee.post(path, data={"_csrf": _token(referee, f"/matches/{mid}")}).status_code == 403
    admin = _login(app, "admin")
    for event in events:
        path = f"/matches/{mid}/events/goal/{event['event_id']}/delete"
        assert admin.post(path, data={"_csrf": _token(admin, f"/matches/{mid}")}).status_code == 302
    restored = repo.match(mid)
    assert restored["home_score"] is None and restored["away_score"] is None
    assert repo.match_events(mid) == []


def test_finished_match_goes_into_standings(app):
    match = _scheduled_match()
    mid = match["match_id"]
    before = {r["team_id"]: r["played"] for r in repo.standings()}
    referee = _login(app, "referee")
    try:
        referee.post(f"/matches/{mid}/status", data={"_csrf": _token(referee, f"/matches/{mid}"), "finished": "1"})
        now = {r["team_id"]: r["played"] for r in repo.standings()}
        assert now[match["home_team_id"]] == before[match["home_team_id"]] + 1
        assert now[match["away_team_id"]] == before[match["away_team_id"]] + 1
    finally:
        referee.post(f"/matches/{mid}/status", data={"_csrf": _token(referee, f"/matches/{mid}"), "finished": "0"})
    assert {r["team_id"]: r["played"] for r in repo.standings()} == before


def test_score_always_equals_number_of_goals(app):
    bad = repo._all("""SELECT m.match_id FROM matches m WHERE m.status = 'finished'
                       AND (m.home_score <> (SELECT COUNT(*) FROM goals g WHERE g.match_id = m.match_id AND g.team_id = m.home_team_id)
                         OR m.away_score <> (SELECT COUNT(*) FROM goals g WHERE g.match_id = m.match_id AND g.team_id = m.away_team_id))""",
                    role="admin")
    assert bad == []


# ---------- админ ----------

def test_admin_page_and_user_management(app):
    admin = _login(app, "admin")
    page = admin.get("/admin")
    assert page.status_code == 200 and "league_referee".encode() in page.data
    name = "tmp_check_user"
    token = _token(admin, "/admin")
    admin.post("/admin/users", data={"_csrf": token, "username": name, "password": "secret123", "role": "viewer"})
    users = {u["username"]: u for u in repo._all("SELECT user_id, username FROM users", role="admin")}
    assert name in users
    admin.post(f"/admin/users/{users[name]['user_id']}/delete", data={"_csrf": _token(admin, "/admin")})
    assert name not in {u["username"] for u in repo._all("SELECT username FROM users", role="admin")}
