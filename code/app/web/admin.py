"""Админ-панель: пользователи, права ролей, размеры таблиц, резервные копии, удаление событий."""
import datetime

from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for

from app import actions
from app.web.auth import role_required

bp = Blueprint("admin", __name__)

ROLE_RIGHTS = [
    ("admin", "league_admin", "Админ",
     "Читает и меняет все таблицы, управляет пользователями.",
     "GRANT ALL PRIVILEGES ON ALL TABLES ... TO league_admin"),
    ("referee", "league_referee", "Судья",
     "Читает всё, кроме users. Добавляет голы и карточки, меняет счёт и статус матча.",
     "GRANT INSERT ON goals, cards ...; GRANT UPDATE (home_score, away_score, status) ON matches ..."),
    ("viewer", "league_viewer", "Зритель",
     "Только читает команды, игроков, матчи и представления.",
     "GRANT SELECT ON teams, players, matches, v_standings, v_top_scorers, ... TO league_viewer"),
]


def _backups():
    try:
        from scripts import pg_tools
        files = sorted(pg_tools.BACKUPS.glob("*.dump"), reverse=True)[:5]
    except Exception:
        return []
    return [{"name": f.name, "size_kb": round(f.stat().st_size / 1024),
             "time": datetime.datetime.fromtimestamp(f.stat().st_mtime)} for f in files]


@bp.get("/admin")
@role_required("admin")
def index():
    return render_template("admin.html", users=actions.list_users(), counts=actions.table_counts(),
                           rights=ROLE_RIGHTS, backups=_backups())


@bp.post("/admin/users")
@role_required("admin")
def create_user():
    try:
        actions.create_user(request.form.get("username", "").strip(), request.form.get("password", ""),
                            request.form.get("role", ""))
        flash("Пользователь создан.", "ok")
    except actions.ActionError as error:
        flash(str(error), "error")
    return redirect(url_for("admin.index"))


@bp.post("/admin/users/<int:user_id>/delete")
@role_required("admin")
def delete_user(user_id):
    try:
        actions.delete_user(user_id, session.get("user_id"))
        flash("Пользователь удалён.", "ok")
    except actions.ActionError as error:
        flash(str(error), "error")
    return redirect(url_for("admin.index"))


@bp.post("/admin/backup")
@role_required("admin")
def backup():
    try:
        from scripts import pg_tools
        pg_tools.backup()
        flash("Резервная копия создана.", "ok")
    except Exception as error:  # pg_dump не найден в PATH, нет прав на папку и т. п.
        flash(f"Не удалось создать копию: {error}. Проверьте, что pg_dump доступен в PATH.", "error")
    return redirect(url_for("admin.index"))


@bp.post("/matches/<int:match_id>/events/<kind>/<int:event_id>/delete")
@role_required("admin")
def delete_event(match_id, kind, event_id):
    if kind not in ("goal", "card"):
        abort(404)
    try:
        if kind == "goal":
            actions.delete_goal(match_id, event_id)
        else:
            actions.delete_card(match_id, event_id)
        flash("Событие удалено.", "ok")
    except actions.ActionError as error:
        flash(str(error), "error")
    return redirect(url_for("public.match_detail", match_id=match_id))
