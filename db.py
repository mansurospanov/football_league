import psycopg2
from config import DB_CONFIG


def get_connection():
    """Открывает новое подключение к базе football_league."""
    return psycopg2.connect(**DB_CONFIG)