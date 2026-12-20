"""Страницы, доступные всем: таблица, матчи, бомбардиры, команды, игроки."""
from flask import Blueprint, abort, jsonify, render_template, request, session

from app import repo
from app.web.filters import POSITIONS

bp = Blueprint("public", __name__)

PER_PAGE = 24


@bp.get("/")
def standings():
    return render_template("standings.html", rows=repo.standings(), info=repo.season_info(),
                           next_matches=repo.upcoming_matches(6), scorers=repo.top_scorers(5))


@bp.get("/scorers")
def scorers():
    return render_template("scorers.html", rows=repo.top_scorers(30))


@bp.get("/matches")
def matches():
    info = repo.season_info()
    total = info["total_tours"] or 1
    tour = request.args.get("tour", type=int) or info["current_tour"] or 1
    tour = max(1, min(tour, total))
    return render_template("matches.html", rows=repo.matches(tour), tour=tour, total=total)


@bp.get("/matches/<int:match_id>")
def match_detail(match_id):
    match = repo.match(match_id)
    if not match:
        abort(404)
    squads = None
    if session.get("role") in ("referee", "admin"):
        squads = repo.match_squads(match["home_team_id"], match["away_team_id"])
    return render_template("match.html", m=match, events=repo.match_events(match_id), squads=squads)


@bp.get("/teams")
def teams():
    places = {row["team_id"]: i for i, row in enumerate(repo.standings(), 1)}
    return render_template("teams.html", rows=repo.teams(), places=places)


@bp.get("/teams/<int:team_id>")
def team_detail(team_id):
    team = repo.team(team_id)
    if not team:
        abort(404)
    table = repo.standings()
    place = next((i for i, row in enumerate(table, 1) if row["team_id"] == team_id), None)
    stats = next((row for row in table if row["team_id"] == team_id), None)
    return render_template("team.html", t=team, place=place, s=stats,
                           squad=repo.team_squad(team_id), matches=repo.team_matches(team_id))


@bp.get("/players")
def players():
    team_id = request.args.get("team", type=int)
    position = request.args.get("pos", "")
    position = position if position in POSITIONS else None
    q = request.args.get("q", "").strip()[:60]
    total = repo.players_count(team_id, position, q)
    pages = max((total + PER_PAGE - 1) // PER_PAGE, 1)
    page = max(1, min(request.args.get("page", 1, type=int), pages))
    rows = repo.players(team_id, position, q, page, PER_PAGE)
    return render_template("players.html", rows=rows, total=total, page=page, pages=pages,
                           team_id=team_id, pos=position or "", q=q, teams=repo.team_options())


@bp.get("/players/<int:player_id>.json")
def player_json(player_id):
    player = repo.player_card(player_id)
    if not player:
        abort(404)
    if player["birth_date"]:
        player["birth_date"] = player["birth_date"].isoformat()
    return jsonify(player)
