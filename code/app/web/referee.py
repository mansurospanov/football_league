"""Действия судьи на странице матча: гол, карточка, начало и завершение матча."""
from flask import Blueprint, abort, flash, redirect, request, session, url_for

from app import actions
from app.web.auth import role_required

bp = Blueprint("referee", __name__)


def _int(name, lo=None, hi=None):
    try:
        value = int(request.form[name])
    except (KeyError, ValueError):
        abort(400)
    if (lo is not None and value < lo) or (hi is not None and value > hi):
        abort(400)
    return value


def _opt_int(name):
    raw = request.form.get(name, "").strip()
    if not raw:
        return None
    try:
        return int(raw)
    except ValueError:
        abort(400)


def _back(match_id):
    return redirect(url_for("public.match_detail", match_id=match_id))


@bp.post("/matches/<int:match_id>/goal")
@role_required("referee", "admin")
def add_goal(match_id):
    try:
        actions.add_goal(session["role"], match_id, _int("player_id", 1), _int("minute", 1, 130),
                         "is_penalty" in request.form, "is_own_goal" in request.form, _opt_int("assist_id"))
        flash("Гол записан, счёт обновлён.", "ok")
    except actions.ActionError as error:
        flash(str(error), "error")
    return _back(match_id)


@bp.post("/matches/<int:match_id>/card")
@role_required("referee", "admin")
def add_card(match_id):
    try:
        actions.add_card(session["role"], match_id, _int("player_id", 1), _int("minute", 1, 130),
                         request.form.get("card_type", ""))
        flash("Карточка записана.", "ok")
    except actions.ActionError as error:
        flash(str(error), "error")
    return _back(match_id)


@bp.post("/matches/<int:match_id>/status")
@role_required("referee", "admin")
def set_status(match_id):
    finished = request.form.get("finished") == "1"
    try:
        actions.set_status(session["role"], match_id, finished)
        flash("Матч завершён, таблица пересчитана." if finished else "Матч возвращён в расписание.", "ok")
    except actions.ActionError as error:
        flash(str(error), "error")
    return _back(match_id)
