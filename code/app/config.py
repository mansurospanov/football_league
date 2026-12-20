import os

from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "5432")),
    "dbname": os.getenv("DB_NAME", "football_league"),
    "user": os.environ["DB_USER"],
    "password": os.environ["DB_PASSWORD"],
}

ROLE_ADMIN = "league_admin"
ROLE_REFEREE = "league_referee"
ROLE_VIEWER = "league_viewer"

ROLE_PASSWORDS = {
    ROLE_ADMIN: os.environ["ROLE_ADMIN_PASSWORD"],
    ROLE_REFEREE: os.environ["ROLE_REFEREE_PASSWORD"],
    ROLE_VIEWER: os.environ["ROLE_VIEWER_PASSWORD"],
}