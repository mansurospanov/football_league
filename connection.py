import psycopg2

from app.config import DB_CONFIG, ROLE_PASSWORDS


def get_connection():
    """Открывает новое подключение к базе football_league."""
    return psycopg2.connect(**DB_CONFIG)


def get_connection_as(role):
    """Открывает подключение к базе под указанной ролью."""
    params = {**DB_CONFIG, "user": role, "password": ROLE_PASSWORDS[role]}
    return psycopg2.connect(**params)