"""Пулы соединений с базой: по одному на роль сайта (зритель, судья, админ).

Сайт подключается к PostgreSQL под ролью БД, которая соответствует роли пользователя,
поэтому права GRANT/REVOKE из недели 3 защищают данные на уровне самой базы,
а не только в коде Python.
"""
from contextlib import contextmanager
from threading import Lock

from psycopg2 import pool
from psycopg2.extras import RealDictCursor

from app.config import DB_CONFIG, ROLE_ADMIN, ROLE_PASSWORDS, ROLE_REFEREE, ROLE_VIEWER

DB_ROLE = {"viewer": ROLE_VIEWER, "referee": ROLE_REFEREE, "admin": ROLE_ADMIN}

_pools = {}
_lock = Lock()


def _get_pool(site_role):
    with _lock:
        if site_role not in _pools:
            db_role = DB_ROLE[site_role]
            params = {**DB_CONFIG, "user": db_role, "password": ROLE_PASSWORDS[db_role]}
            _pools[site_role] = pool.ThreadedConnectionPool(1, 5, **params)
        return _pools[site_role]


@contextmanager
def cursor(site_role="viewer", commit=False):
    """Выдаёт курсор (строки приходят как словари). После блока with:
    commit=True сохраняет изменения, иначе всё откатывается. При ошибке всегда откат."""
    p = _get_pool(site_role)
    conn = p.getconn()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            yield cur
        if commit:
            conn.commit()
        else:
            conn.rollback()
    except Exception:
        conn.rollback()
        raise
    finally:
        p.putconn(conn)
