"""Футбольная лига: Flask-приложение.

Запуск из корня проекта:  flask --app app run --debug
"""
import os
import secrets

import psycopg2
from flask import Flask, render_template, session

from app import config  # noqa: F401  (подгружает настройки из .env)
from app.web import filters, security


def create_app():
    app = Flask(__name__)

    secret = os.environ.get("SECRET_KEY")
    if not secret:
        secret = secrets.token_hex(32)
        print("ВНИМАНИЕ: SECRET_KEY не задан в .env, входы будут сбрасываться при перезапуске.")
    app.config.update(SECRET_KEY=secret, SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")

    filters.init_filters(app)
    security.init_csrf(app)

    from app.web import admin, auth, public, referee
    for module in (public, auth, referee, admin):
        app.register_blueprint(module.bp)

    @app.context_processor
    def inject_user():
        role = session.get("role", "viewer")
        return {"role": role, "username": session.get("username"),
                "is_staff": role in ("referee", "admin")}

    def error_page(code, title, text):
        return render_template("error.html", code=code, title=title, text=text), code

    @app.errorhandler(400)
    def bad_request(_):
        return error_page(400, "Запрос не принят", "Форма устарела или заполнена неверно. Обновите страницу и повторите.")

    @app.errorhandler(403)
    def forbidden(_):
        return error_page(403, "Нет доступа", "Для этого действия нужна другая роль. Войдите под нужной учётной записью.")

    @app.errorhandler(404)
    def not_found(_):
        return error_page(404, "Страница не найдена", "Такой страницы нет. Вернитесь к турнирной таблице.")

    @app.errorhandler(psycopg2.OperationalError)
    def db_down(_):
        return error_page(503, "Нет связи с базой", "Не удаётся подключиться к PostgreSQL. Проверьте, что сервер запущен и пароли в .env верны.")

    @app.errorhandler(psycopg2.Error)
    def db_error(_):
        return error_page(500, "Ошибка базы данных", "Запрос к базе не выполнен. Подробности смотрите в окне терминала.")

    return app
