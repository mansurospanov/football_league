"""Защита форм от подделки запросов (CSRF): в каждую форму кладётся одноразовый для сессии токен."""
import secrets

from flask import abort, request, session


def csrf_token():
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_hex(16)
    return session["_csrf"]


def init_csrf(app):
    app.jinja_env.globals["csrf_token"] = csrf_token

    @app.before_request
    def check_csrf():
        if request.method == "POST":
            sent = request.form.get("_csrf", "")
            expected = session.get("_csrf", "")
            if not sent or not expected or not secrets.compare_digest(sent, expected):
                abort(400)
