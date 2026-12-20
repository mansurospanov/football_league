"""Вход и выход. Пароли хранятся только в виде хэшей (werkzeug)."""
from functools import wraps

from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from app.db.pool import cursor

bp = Blueprint("auth", __name__)


def role_required(*roles):
    """Пускает только перечисленные роли: гостя отправляет на вход, чужую роль останавливает (403)."""
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            current = session.get("role")
            if current is None:
                flash("Сначала войдите в систему.", "info")
                return redirect(url_for("auth.login"))
            if current not in roles:
                abort(403)
            return view(*args, **kwargs)
        return wrapper
    return decorator


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        with cursor("admin") as cur:  # таблицу users читает только league_admin
            cur.execute("SELECT user_id, username, password_hash, role FROM users WHERE username = %s",
                        (username,))
            user = cur.fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session.update(user_id=user["user_id"], username=user["username"], role=user["role"])
            flash(f"Добро пожаловать, {user['username']}.", "ok")
            return redirect(url_for("public.standings"))
        flash("Неверный логин или пароль.", "error")
    return render_template("login.html")


@bp.post("/logout")
def logout():
    session.clear()
    flash("Вы вышли из системы.", "info")
    return redirect(url_for("public.standings"))
